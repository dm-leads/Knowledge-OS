"""Тесты пакета по критериям приёмки постановки (21.11.2026): 1 — нейтральность, 2 — маска секретов,
3 — новый номер без правки кода, 4 — стоп не переключает номер, 6 — onboard; плюс разрешённые чаты и обезличивание.
Сеть не нужна: пробы Telegram подменяются."""
from __future__ import annotations

import asyncio
import io
import re
import sys
from pathlib import Path

import pytest

import lead_catcher
from lead_catcher import accounts as A
from lead_catcher import cli, collect, profile as P, stops
from lead_catcher.onboard import onboard
from lead_catcher.redact import clean

PKG = Path(lead_catcher.__file__).parent
FAKE = {"ID1": "11111111", "HASH1": "a" * 32, "ID2": "22222222", "HASH2": "b" * 32,
        "ID3": "33333333", "HASH3": "c" * 32,
        # выдуманные значения собираются из частей, чтобы сканер секретов канона не принял тест за утечку
        "PROXY": "http://" + "proxyuser" + ":" + "proxypass99" + "@10.0.0.1:8000"}
MT_SECRET = "dd" + "0123456789abcdef"


def make_instance(tmp: Path, accounts=((1, "ID1", "HASH1"), (2, "ID2", "HASH2"))) -> Path:
    env = tmp / "secrets" / ".env"
    env.parent.mkdir(parents=True)
    env.write_text("\n".join(f"{k}={v}" for k, v in FAKE.items()), encoding="utf-8")
    inst = tmp / "proj" / "lead_catcher_instance"
    onboard(inst, str(env), str(tmp / "sessions"), list(accounts), ["PROXY"])
    return inst


# 1. Нейтральность: в коде пакета нет имён проектов, путей проектов и имён переменных конкретных ключей.
def test_package_is_neutral():
    banned = re.compile(r"Бризекс|Breezeks|breezeks|Учебный центр|ЖК|TG_API_MAIN|Second Brain|redmi", re.I)
    hits = [f"{f.name}:{i}" for f in PKG.rglob("*.py") if "tests" not in f.parts
            for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1) if banned.search(line)]
    assert hits == []


# 6. onboard создаёт профиль, список чатов, data/, .gitignore; не перезаписывает; сессии в git — отказ.
def test_onboard_creates_and_refuses(tmp_path):
    inst = make_instance(tmp_path)
    for name in ("profile.yaml", "allowed_chats.txt", ".gitignore"):
        assert (inst / name).is_file()
    assert "*.session" in (inst / ".gitignore").read_text(encoding="utf-8")
    p = P.load(inst)
    assert sorted(p.accounts) == [1, 2] and p.active == 1
    with pytest.raises(SystemExit):
        onboard(inst, "x", str(tmp_path / "sessions"), [(1, "ID1", "HASH1")], [])
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    with pytest.raises(SystemExit, match="git"):
        onboard(repo / "inst", "x", str(repo / "sessions"), [(1, "ID1", "HASH1")], [])


def test_profile_rejects_values_instead_of_names(tmp_path):
    inst = make_instance(tmp_path)
    f = inst / "profile.yaml"
    f.write_text(f.read_text(encoding="utf-8").replace("api_id: ID1", "api_id: 11111111"), encoding="utf-8")
    with pytest.raises(P.ProfileError):
        P.load(inst)


# 2. Маска: значения ключей и логин/пароль прокси не встречаются в выводе status.
def test_status_output_has_no_secrets(tmp_path, monkeypatch):
    inst = make_instance(tmp_path)

    async def fake_probe(acc):
        return f"приняты (id {acc.api_id}, hash {acc.api_hash})"  # нарочно пытается напечатать секреты

    async def fake_check(acc, p=None):
        return "входа нет"

    monkeypatch.setattr(A, "probe_keys", fake_probe)
    monkeypatch.setattr(A, "check_session", fake_check)
    buf = io.StringIO()
    monkeypatch.setattr(sys, "stdout", buf)
    monkeypatch.setattr(sys, "stderr", io.StringIO())
    assert cli.main(["--instance", str(inst), "status"]) == 0
    out = buf.getvalue()
    assert "№1" in out and "№2" in out
    for v in ("11111111", "a" * 32, "22222222", "b" * 32, "proxyuser", "proxypass99"):
        assert v not in out, v
    assert "10.0.0.1:8000" in out  # адрес прокси без логина виден — по нему понятно, какой путь


# 3. Новый номер — только строками .env и профиля, без правки кода.
def test_third_account_by_config_only(tmp_path, monkeypatch):
    inst = make_instance(tmp_path)
    f = inst / "profile.yaml"
    f.write_text(f.read_text(encoding="utf-8").replace(
        "data_dir:", "  3: {api_id: ID3, api_hash: HASH3, session: tg_reader_3, proxy: null}\ndata_dir:"),
        encoding="utf-8")
    p = P.load(inst)
    assert sorted(p.accounts) == [1, 2, 3]
    acc = A.resolve(p, 3)
    assert acc.api_id == 33333333 and acc.session_path.name == "tg_reader_3"
    assert "PROXY" in acc.net_label


def test_same_session_for_two_numbers_rejected(tmp_path):
    inst = make_instance(tmp_path)
    f = inst / "profile.yaml"
    f.write_text(f.read_text(encoding="utf-8").replace("session: tg_reader_2", "session: tg_reader_1"),
                 encoding="utf-8")
    with pytest.raises(P.ProfileError, match="одна сессия"):
        P.load(inst)


# 4. Стоп-сигнал останавливает сбор, пишет журнал и НЕ переключает активный номер.
def test_stop_does_not_switch(tmp_path, monkeypatch):
    from telethon import errors

    inst = make_instance(tmp_path)
    (inst / "allowed_chats.txt").write_text("@good_chat\n", encoding="utf-8")
    (tmp_path / "sessions" / "tg_reader_2.session").write_bytes(b"")
    p = P.load(inst)
    acc = A.resolve(p, 1)

    class FakeClient:
        async def connect(self): pass
        async def disconnect(self): pass
        async def is_user_authorized(self): return True

        def iter_messages(self, *a, **k):
            async def gen():
                raise errors.PeerFloodError(request=None)
                yield  # noqa
            return gen()

    monkeypatch.setattr(collect, "client", lambda acc: FakeClient())
    monkeypatch.setattr(collect, "pause", lambda *a, **k: asyncio.sleep(0))
    with pytest.raises(stops.StopSignal) as e:
        asyncio.run(collect.read_sample(p, acc, ["@good_chat"]))
    assert e.value.code == stops.STOP_EXIT and e.value.account == 1
    assert P.load(inst).active == 1
    assert A.last_stop(p, 1)["kind"].startswith("PeerFlood")


def test_flood_wait_classification():
    from telethon import errors

    assert stops.classify(errors.FloodWaitError(request=None, capture=301)).startswith("ожидание")
    assert stops.classify(errors.FloodWaitError(request=None, capture=30)) is None
    assert stops.classify(ValueError()) is None


def test_use_changes_only_active_line(tmp_path):
    inst = make_instance(tmp_path)
    before = (inst / "profile.yaml").read_text(encoding="utf-8")
    out, err = sys.stdout, sys.stderr
    try:
        cli.main(["--instance", str(inst), "use", "2"])
    finally:
        sys.stdout, sys.stderr = out, err
    after = (inst / "profile.yaml").read_text(encoding="utf-8")
    assert P.load(inst).active == 2
    assert [l for l in before.splitlines() if not l.startswith("active:")] == \
           [l for l in after.splitlines() if not l.startswith("active:")]


def test_reading_outside_allowed_chats_refused(tmp_path):
    inst = make_instance(tmp_path)
    (inst / "allowed_chats.txt").write_text("@good_chat\nhttps://t.me/other_chat\n", encoding="utf-8")
    p = P.load(inst)
    assert collect.guard_allowed(p, ["@Good_Chat", "t.me/other_chat"]) == ["good_chat", "other_chat"]
    with pytest.raises(P.ProfileError, match="нет в"):
        collect.guard_allowed(p, ["@good_chat", "@strange"])


def test_redact():
    s = clean("Позвоните +7 (812) 345-67-89, пишите @ivan_petrov или test@mail.ru, кв. 45, t.me/somechat")
    for bad in ("812", "ivan_petrov", "mail.ru", "45", "somechat"):
        assert bad not in s


# --- по находкам независимой проверки 21.11.2026 ---
def test_mask_covers_mtproto_secret_and_short_password(tmp_path):
    inst = make_instance(tmp_path)
    env = tmp_path / "secrets" / ".env"
    env.write_text(env.read_text(encoding="utf-8") +
                   "\nMT=tg://proxy?server=1.2.3.4&port=443&" + "secret" + "=" + MT_SECRET + "\n"
                   "SHORTP=http://u1:abc@1.1.1.1:80\n", encoding="utf-8")
    f = inst / "profile.yaml"
    f.write_text(f.read_text(encoding="utf-8").replace("proxy_env: [PROXY]", "proxy_env: [MT, SHORTP, PROXY]"),
                 encoding="utf-8")
    p = P.load(inst)
    assert MT_SECRET not in p.mask("secret" + "=" + MT_SECRET)
    assert "abc" not in p.mask("pass abc end")


@pytest.mark.parametrize("sep", ["-", "‐", "‑", "‒", "–", "—", "―", "−", "﹣",
                                 "－", " ", " ", " ", " ", ".", " ‑ "])
def test_redact_phone_any_separator(sep):
    """1.15.1: телефон с любыми дефисами, тире и пробелами внутри (06.12.2026 прошёл номер с U+2011)."""
    for raw in (f"8{sep}916{sep}123{sep}45{sep}67", f"+7{sep}(916){sep}123{sep}45{sep}67", f"8916{sep}1234567"):
        s = clean(f"Звоните Ивану {raw} в любое время")
        assert "[телефон]" in s and "123" not in s and "916" not in s, (repr(sep), s)


def test_redact_any_http_link():
    """1.16.1: любая ссылка с http(s) или www — пометкой (07.12.2026 прошла ссылка на профиль Авито)."""
    s = clean("Телефон для связи: 80001234567https://www.avito.ru/user/0000000000000000/profile?src=sharing "
              "и сайт www.master-ivan.ru/prices")
    for bad in ("avito", "0000000000000000", "master-ivan", "1234567"):   # номер заведомо фиктивный (8 000 …)
        assert bad not in s, s
    assert s.count("[ссылка]") == 2


def test_redact_social_links():
    s = clean("пишите vk.com/id12345 или https://instagram.com/ivan.petrov, tg://user?id=123456")
    for bad in ("id12345", "ivan.petrov", "123456"):
        assert bad not in s


def test_onboard_refuses_secrets_in_git(tmp_path):
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    with pytest.raises(SystemExit, match="секретов"):
        onboard(repo / "inst", str(repo / ".env"), str(tmp_path / "sessions"), [(1, "ID1", "HASH1")], [])


def test_split_window_and_url():
    assert P.split_window("@chat:72") == ("@chat", 72)
    assert P.split_window("https://t.me/chat") == ("https://t.me/chat", None)
    assert P.split_window("https://t.me/chat:48") == ("https://t.me/chat", 48)


def test_bad_proxy_port_is_profile_error():
    with pytest.raises(P.ProfileError):
        A.parse_proxy("X", "http://h:99999")
    with pytest.raises(P.ProfileError):
        A.parse_proxy("X", "http://h:abc")
    assert A.parse_proxy("X", "socks5h://h:1080")[1]["proxy"]["proxy_type"] == "socks5"


def test_proxy_env_must_be_list(tmp_path):
    inst = make_instance(tmp_path)
    f = inst / "profile.yaml"
    f.write_text(f.read_text(encoding="utf-8").replace("proxy_env: [PROXY]", "proxy_env: PROXY"), encoding="utf-8")
    with pytest.raises(P.ProfileError, match="список"):
        P.load(inst)


class _Msg:
    def __init__(self, i, text):
        import datetime as dt
        self.id, self.message, self.date = i, text, dt.datetime.now(dt.timezone.utc)


def _fake_client(script):
    """script: {чат: список сообщений или исключение}."""
    class FC:
        async def connect(self): pass
        async def disconnect(self): pass
        async def is_user_authorized(self): return True

        def iter_messages(self, g, **k):
            item = script[g]

            async def gen():
                if isinstance(item, BaseException):
                    raise item
                for m in item:
                    yield m
            return gen()
    return FC()


def test_flood_wait_under_5min_is_waited_not_skipped(tmp_path, monkeypatch):
    from telethon import errors

    inst = make_instance(tmp_path)
    (inst / "allowed_chats.txt").write_text("@a\n@b\n", encoding="utf-8")
    p = P.load(inst)
    slept = []

    async def fake_sleep(s):
        slept.append(s)

    monkeypatch.setattr(collect.asyncio, "sleep", fake_sleep)
    monkeypatch.setattr(collect, "pause", lambda *a, **k: fake_sleep(0))
    monkeypatch.setattr(collect, "client", lambda acc: _fake_client(
        {"a": errors.FloodWaitError(request=None, capture=200), "b": [_Msg(1, "душно в квартире")]}))
    rc = asyncio.run(collect.read_sample(p, A.resolve(p, 1), ["@a", "@b"]))
    assert rc == 0 and 205 in slept
    assert A.last_stop(p, 1) is None


def test_read_sample_summary_counts_authors_without_ids(tmp_path, monkeypatch):
    """1.11.0: сводка по группе — только числа: служебные отдельно, уникальные авторы без идентификаторов."""
    import csv as _csv

    inst = make_instance(tmp_path)
    (inst / "allowed_chats.txt").write_text("@a\n", encoding="utf-8")
    p = P.load(inst)
    msgs = [_Msg(1, "душно"), _Msg(2, "проветриваю"), _Msg(3, "ещё вопрос"), _Msg(4, "")]
    for m, sender in zip(msgs, [101, 101, 202, None]):
        m.sender_id, m.action = sender, None
    msgs[3].action = "вступил в группу"
    monkeypatch.setattr(collect, "pause", lambda *a, **k: asyncio.sleep(0))
    monkeypatch.setattr(collect, "client", lambda acc: _fake_client({"a": msgs}))
    assert asyncio.run(collect.read_sample(p, A.resolve(p, 1), ["@a"])) == 0
    sf = next(collect.out_dir(p).glob("сводка-выборки*.csv"))
    row = list(_csv.DictReader(sf.open(encoding="utf-8-sig"), delimiter=";"))[0]
    assert (row["прочитано"], row["служебных"], row["от_людей"], row["уникальных_авторов"]) == ("4", "1", "3", "2")
    assert "101" not in sf.read_text(encoding="utf-8-sig") and "202" not in sf.read_text(encoding="utf-8-sig")


def test_strict_flood_stops_reading(tmp_path, monkeypatch):
    from telethon import errors

    inst = make_instance(tmp_path)
    (inst / "allowed_chats.txt").write_text("@a\n", encoding="utf-8")
    p = P.load(inst)
    monkeypatch.setattr(collect, "pause", lambda *a, **k: asyncio.sleep(0))
    monkeypatch.setattr(collect, "client", lambda acc: _fake_client({"a": errors.FloodWaitError(request=None, capture=10)}))
    with pytest.raises(stops.StopSignal):
        asyncio.run(collect.read_sample(p, A.resolve(p, 1), ["@a"], strict=True))


def test_search_raw_matches_count_duplicates_and_day_cap(tmp_path, monkeypatch):
    """1.11.1: совпадения считаются до удаления повторов; day_cap только понижает потолок."""
    import csv as _csv

    inst = make_instance(tmp_path)
    (inst / "allowed_chats.txt").write_text("@a\n@b\n", encoding="utf-8")
    p = P.load(inst)
    monkeypatch.setattr(collect, "pause", lambda *a, **k: asyncio.sleep(0))
    same = [_Msg(1, "Реклама: бризеры"), _Msg(2, "Реклама: бризеры")]
    monkeypatch.setattr(collect, "client", lambda acc: _fake_client({"a": same, "b": [_Msg(3, "Реклама: бризеры")]}))
    assert asyncio.run(collect.search_groups(p, A.resolve(p, 1), ["@a", "@b"], ["реклама"], day_cap=300)) == 0
    sf = next(collect.out_dir(p).glob("сводка-поиска*.csv"))
    rows = {r["группа"]: r for r in _csv.DictReader(sf.open(encoding="utf-8-sig"), delimiter=";")}
    assert rows["@a"]["совпадений"] == "2" and rows["@b"]["совпадений"] == "1" and rows["@b"]["новых_текстов_в_выборку"] == "0"


def test_search_stops_on_request_timeout(tmp_path, monkeypatch):
    """1.16.0: запрос дольше pace.request_timeout_s — прогон стоит, причина в data/timeouts.jsonl, а не тишина часами
    (06.12.2026 поиск висел 4+ ч без записи). Номер не стопится: stops.jsonl не пишется."""
    import json as _json

    inst = make_instance(tmp_path)
    (inst / "allowed_chats.txt").write_text("@a\n@b\n", encoding="utf-8")
    f = inst / "profile.yaml"
    f.write_text(f.read_text(encoding="utf-8").replace("pace:", "pace:\n  request_timeout_s: 10", 1), encoding="utf-8")
    p = P.load(inst)
    assert p.request_timeout_s == 10
    monkeypatch.setattr(collect, "pause", lambda *a, **k: asyncio.sleep(0))

    class Hang:
        async def connect(self): pass
        async def disconnect(self): pass
        async def is_user_authorized(self): return True

        def iter_messages(self, g, **k):
            async def gen():
                await asyncio.sleep(3600)
                yield None
            return gen()

    monkeypatch.setattr(collect, "client", lambda acc: Hang())
    real_wait_for = asyncio.wait_for
    monkeypatch.setattr(collect.asyncio, "wait_for", lambda aw, timeout: real_wait_for(aw, timeout=0.05))
    asyncio.run(collect.search_groups(p, A.resolve(p, 1), ["@a", "@b"], ["реклама"], day_cap=300))
    rec = [_json.loads(x) for x in (p.data_dir / "timeouts.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(rec) == 1 and rec[0]["команда"] == "search-groups" and "@a" in rec[0]["причина"]
    assert A.last_stop(p, 1) is None
    with pytest.raises(P.ProfileError, match="request_timeout_s"):
        f.write_text(f.read_text(encoding="utf-8").replace("request_timeout_s: 10", "request_timeout_s: 5"),
                     encoding="utf-8")
        P.load(inst)


def test_liveness_counts_unique_authors_only():
    """1.13.0: find-chats считает уникальных авторов за 7 дней — служебные и без отправителя не в счёт, наружу число."""
    import datetime as dt
    from types import SimpleNamespace as NS

    now = dt.datetime(2026, 12, 3, 9, 0, tzinfo=dt.timezone.utc)
    u = lambda i: NS(user_id=i)  # noqa: E731
    msgs = [
        NS(date=now - dt.timedelta(hours=1), from_id=u(1), action=None, message="текст"),
        NS(date=now - dt.timedelta(hours=2), from_id=u(1), action=None, message="текст"),
        NS(date=now - dt.timedelta(days=2), from_id=u(2), action=None, message="текст"),
        NS(date=now - dt.timedelta(days=3), from_id=u(3), action="join", message=""),   # служебное
        NS(date=now - dt.timedelta(days=4), from_id=None, action=None, message="текст"),  # анонимный админ
        NS(date=now - dt.timedelta(days=9), from_id=u(4), action=None, message="текст"),  # старше недели
    ]
    n7, last, authors = collect.liveness(msgs, now)
    assert (n7, last, authors) == (5, "03.12.2026", 2)
    assert collect.liveness([], now) == (0, "", 0)


def test_channel_stats_numbers_only():
    """1.14.0: find-chats --channels — постов за 7 дней, просмотры постов старше суток, рекламные посты; только числа."""
    import datetime as dt
    from types import SimpleNamespace as NS

    now = dt.datetime(2026, 12, 3, 12, 0, tzinfo=dt.timezone.utc)
    msgs = [
        NS(date=now - dt.timedelta(hours=3), views=50, action=None, message="свежий пост"),        # моложе суток
        NS(date=now - dt.timedelta(days=2), views=1000, action=None, message="Реклама. ООО Ромашка erid:abc"),
        NS(date=now - dt.timedelta(days=3), views=2000, action=None, message="новости дома"),
        NS(date=now - dt.timedelta(days=10), views=3000, action=None, message="старый пост"),
        NS(date=now - dt.timedelta(days=4), views=None, action="pin", message=""),                   # служебное
    ]
    s = collect.channel_stats(msgs, now)
    assert s["постов за 7 дней"] == 3 and s["постов в расчёте просмотров"] == 3
    assert s["просмотров в среднем"] == 2000 and s["просмотров медиана"] == 2000
    assert s["рекламных постов"] == 1 and s["последний пост"] == "03.12.2026"
    assert all(not isinstance(v, str) or "Ромашка" not in v for v in s.values())
    assert collect.channel_stats([], now)["просмотров в среднем"] == ""


def test_find_chats_resolve_cap_and_gap(tmp_path, monkeypatch, capsys):
    """1.11.3: @адресов за прогон не больше pace.resolve_max_per_run; между прогонами пауза resolve_min_gap_min."""
    import datetime as dt
    import json as _json

    inst = make_instance(tmp_path)
    p = P.load(inst)
    many = [f"@chat{i}" for i in range(p.resolve_max_per_run + 1)]
    assert asyncio.run(collect.find_chats(p, A.resolve(p, 1), many)) == 2
    assert "не больше 40" in capsys.readouterr().out
    p.data_dir.mkdir(parents=True, exist_ok=True)
    (p.data_dir / "resolve-runs.jsonl").write_text(_json.dumps(
        {"time": (dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=5)).isoformat(), "account": 1,
         "handles": 40}) + "\n", encoding="utf-8")
    assert asyncio.run(collect.find_chats(p, A.resolve(p, 1), ["@a"])) == 2
    assert "пауза 30 мин" in capsys.readouterr().out
    # 1.15.0: суточный потолок — 100 @адресов на номер; прогоны давно (пауза соблюдена), но сегодня уже 95
    early = dt.datetime.now().astimezone().replace(hour=0, minute=5, second=0, microsecond=0)
    (p.data_dir / "resolve-runs.jsonl").write_text("".join(_json.dumps(
        {"time": (early + dt.timedelta(minutes=k)).isoformat(), "account": 1, "handles": n}) + "\n"
        for k, n in ((0, 40), (1, 40), (2, 15))), encoding="utf-8")
    if dt.datetime.now().astimezone() - early > dt.timedelta(minutes=40):   # тест в первые минуты суток пропускаем
        assert asyncio.run(collect.find_chats(p, A.resolve(p, 1), [f"@c{i}" for i in range(6)])) == 2
        out = capsys.readouterr().out
        assert "не больше 100" in out and "ещё 5" in out
    f = inst / "profile.yaml"
    with pytest.raises(P.ProfileError, match="resolve_max_per_run"):
        f.write_text(f.read_text(encoding="utf-8").replace("pace:", "pace:\n  resolve_max_per_run: 100", 1),
                     encoding="utf-8")
        P.load(inst)


def test_search_counts_in_day_cap(tmp_path, monkeypatch):
    inst = make_instance(tmp_path)
    f = inst / "profile.yaml"
    f.write_text(f.read_text(encoding="utf-8").replace("messages_per_day_to_model: 500",
                                                       "messages_per_day_to_model: 3"), encoding="utf-8")
    (inst / "allowed_chats.txt").write_text("@a\n", encoding="utf-8")
    p = P.load(inst)
    monkeypatch.setattr(collect, "pause", lambda *a, **k: asyncio.sleep(0))
    monkeypatch.setattr(collect, "client", lambda acc: _fake_client({"a": [_Msg(i, f"текст {i}") for i in range(5)]}))
    asyncio.run(collect.search_groups(p, A.resolve(p, 1), ["@a"], ["душно"]))
    assert collect.day_left(p, collect.out_dir(p)) == 0
    assert asyncio.run(collect.read_sample(p, A.resolve(p, 1), ["@a"])) == 0  # потолок выбран — чтения нет


# --- 1.1.0: общее хранилище сессий устройства и замок ---
def test_session_lock_blocks_second_holder(tmp_path):
    from lead_catcher.lock import SessionBusy, SessionLock

    f = tmp_path / "tg_reader_2.session"
    a = SessionLock(f, "проект А").acquire()
    try:
        with pytest.raises(SessionBusy, match="проект А"):
            SessionLock(f, "проект Б").acquire()
    finally:
        a.release()
    SessionLock(f, "проект Б").acquire().release()  # после снятия — свободна


def test_check_session_reports_busy(tmp_path):
    from lead_catcher.lock import SessionLock

    inst = make_instance(tmp_path)
    p = P.load(inst)
    acc = A.resolve(p, 2)
    acc.session_file.write_bytes(b"")
    held = SessionLock(acc.session_file, "другой проект").acquire()
    try:
        assert asyncio.run(A.check_session(acc, p)).startswith("занята")
    finally:
        held.release()


def test_onboard_accepts_gitignored_store_inside_repo(tmp_path):
    import subprocess

    repo = tmp_path / "kb"
    repo.mkdir()
    subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
    (repo / ".gitignore").write_text("/store/\n", encoding="utf-8")
    store = repo / "store" / "telegram"
    store.mkdir(parents=True)
    (store / ".env").write_text("ID1=1\n", encoding="utf-8")
    made = onboard(tmp_path / "proj" / "inst", str(store / ".env"), str(store), [(1, "ID1", "HASH1")], [])
    assert made
    with pytest.raises(SystemExit, match="gitignore"):
        onboard(tmp_path / "proj" / "inst2", str(store / ".env"), str(repo / "open"), [(1, "ID1", "HASH1")], [])


# --- 1.2.0: карточки групп и администраторы ---
def _chatinfo_client():
    from types import SimpleNamespace as NS

    class FC:
        async def connect(self): pass
        async def disconnect(self): pass
        async def is_user_authorized(self): return True
        async def get_entity(self, name): return NS(title=f"ЖК {name}")

        async def __call__(self, req):
            return NS(full_chat=NS(about="Админ сети чатов: @net_admin_x, реклама — t.me/net_ads", participants_count=4000,
                                   linked_chat_id=None))

        def iter_participants(self, ent, filter=None):
            async def gen():
                yield NS(username="admin_one", bot=False)
                yield NS(username=None, bot=True)
            return gen()
    return FC()


def test_chat_info_needs_private_dir(tmp_path, monkeypatch):
    inst = make_instance(tmp_path)
    p = P.load(inst)
    monkeypatch.setattr(collect, "client", lambda acc: _chatinfo_client())
    with pytest.raises(P.ProfileError, match="private_dir"):
        asyncio.run(collect.chat_info(p, A.resolve(p, 1), ["@a_chat"]))


def test_chat_info_keeps_contacts_out_of_project_data(tmp_path, monkeypatch):
    inst = make_instance(tmp_path)
    f = inst / "profile.yaml"
    f.write_text(f.read_text(encoding="utf-8") + f'private_dir: "{(tmp_path / "private").as_posix()}"\n',
                 encoding="utf-8")
    p = P.load(inst)
    monkeypatch.setattr(collect, "client", lambda acc: _chatinfo_client())
    monkeypatch.setattr(collect, "pause", lambda *a, **k: asyncio.sleep(0))
    assert asyncio.run(collect.chat_info(p, A.resolve(p, 1), ["@a_chat", "@b_chat"])) == 0
    public = "".join(x.read_text(encoding="utf-8-sig") for x in p.data_dir.rglob("описания чатов-*.csv"))
    private = "".join(x.read_text(encoding="utf-8-sig") for x in (tmp_path / "private").rglob("*.csv"))
    assert "@a_chat" in public and ";да;" in public
    for secret in ("net_admin_x", "admin_one", "net_ads"):
        assert secret not in public and secret in private


# --- вход: номер и способ доставки кода (1.2.1) ---

def test_normalize_phone():
    body = "912" + "0000001"                      # фейковый номер собран из частей — сканер ПДн канона
    want = "+" + "7" + body
    assert A.normalize_phone("8" + " (" + body[:3] + ") " + body[3:]) == want
    assert A.normalize_phone("+" + "7 " + body[:3] + " " + body[3:]) == want
    assert A.normalize_phone("7" + body) == want
    with pytest.raises(P.ProfileError):
        A.normalize_phone("12345")


def test_describe_code_app_then_sms():
    from telethon.tl.types import auth as T
    sent = T.SentCode(type=T.SentCodeTypeApp(length=5), phone_code_hash="h",
                      next_type=T.CodeTypeSms(), timeout=60)
    text = A.describe_code(sent)
    assert "НЕ по SMS" in text and "по SMS" in text.split("Не пришёл")[1] and "60" in text
    last = T.SentCode(type=T.SentCodeTypeSms(length=5), phone_code_hash="h")
    assert "Другого способа" in A.describe_code(last)


def test_cli_error_is_printed_not_silent(tmp_path, capsys):
    rc = cli.main(["--instance", str(tmp_path / "nope"), "status"])
    assert rc == 3 and "ОШИБКА" in capsys.readouterr().err


def test_qr_svg_renders(tmp_path):
    import qrcode
    import qrcode.image.svg
    out = tmp_path / "q.svg"
    qrcode.make("tg://login?token=" + "x" * 40, image_factory=qrcode.image.svg.SvgFillImage).save(str(out))
    assert out.read_text(encoding="utf-8").lstrip().startswith("<")


def test_desktop_identity_reaches_client(tmp_path):
    acc = A.Account(1, 12345, "0" * 32, tmp_path / "s", "напрямую", {})
    assert A.client(acc, memory=True).session is not None  # умолчания Telethon
    d = A.with_overrides(None, acc, None, False, desktop=True)
    assert d.device["lang_code"] == "ru" and "x64" in d.device["app_version"]
    c = A.client(d, memory=True)
    assert c._init_request.lang_code == "ru"
    assert c._init_request.device_model == d.device["device_model"]
    assert A._as_requested(acc, {"desktop": True}).device == d.device
    assert A._as_requested(acc, {}).device == {}


# --- 1.12.0: ветка переписки вокруг вопроса ---
class _M:
    def __init__(self, id, sender, text, reply=None, action=None):
        import datetime as _dt
        self.id, self.sender_id, self.message, self.action = id, sender, text, action
        self.reply_to = type("R", (), {"reply_to_msg_id": reply})() if reply else None
        self.date = _dt.datetime(2026, 11, 1, 12, 0) + _dt.timedelta(minutes=id)


def test_thread_view_keeps_chain_and_author_drops_others():
    msgs = [_M(10, 1, "посоветуйте кондиционер, звоните " + "+" + "7 911 " + "123-45-67"), _M(11, 2, "чужой разговор"),
            _M(12, 3, "мы брали у @klimat_master", reply=10), _M(13, 1, "спасибо, а цена?", reply=12),
            _M(14, 4, "у нас тоже", reply=13), _M(15, 2, "ответ в чужом", reply=11), None,
            _M(16, 1, "купили уже"), _M(17, 5, "", reply=10), _M(18, 6, "вступил", action=object())]
    v = collect.thread_view(10, 1, msgs)
    assert [x["роль"] for x in v] == ["вопрос", "сосед", "автор", "сосед", "автор"]
    joined = " ".join(x["текст"] for x in v)
    assert "чужой" not in joined and "ответ в чужом" not in joined
    assert "[телефон]" in joined and "[ник]" in joined and "911 123" not in joined
    assert all("sender" not in k and "id" not in k for x in v for k in x)


def test_thread_refuses_chat_outside_allowed(tmp_path, monkeypatch):
    inst = make_instance(tmp_path)
    p = P.load(inst)
    with pytest.raises(P.ProfileError):
        asyncio.run(collect.threads(p, None, ["https://t.me/not_allowed_chat_x/5"]))


def test_link_re_parses_public_and_private():
    assert collect.LINK_RE.search("https://t.me/sungorod/547494").groups() == ("sungorod", "547494")
    assert collect.LINK_RE.search("t.me/c/123456/78").groups() == ("123456", "78")


def test_thread_view_parents_come_first():
    parent = _M(5, 9, "отдам корзину для кондиционера")
    v = collect.thread_view(10, 1, [_M(10, 1, "заберу", reply=5)], parents=[parent])
    assert [x["роль"] for x in v] == ["до вопроса", "вопрос"] and "корзину" in v[0]["текст"]


def test_flat_lists_redacted():
    assert clean("Пока что нас две квартиры, 70 и 61.") == "Пока что нас две [квартира]."
    assert "12" not in clean("кв 12, 14 и 16") and "квартира" in clean("в квартире 5 жарко")
    assert clean("Квартира большая") == "Квартира большая"
