"""Тесты контакта с администраторами и ботами (ADR-0010): выключено по умолчанию, белый список, тип адресата,
утверждённый шаблон, подстановка полей, сухой прогон, лимит новых в сутки, окно, повтор администратору, бот — только
после ответа, стоп-кран, свежий стоп номера, стоп-сигнал, «не пишите» в стоп-лист. Сеть не нужна."""
from __future__ import annotations

import asyncio
import csv
import datetime as dt

import pytest

from lead_catcher import accounts as A
from lead_catcher import collect, contact as K, profile as P, stops
from lead_catcher.tests.test_lead_catcher import make_instance

PHRASE = "из компании Ромашка"
NOON = dt.datetime(2026, 12, 1, 9, 0, tzinfo=dt.timezone.utc)   # 12:00 при UTC+3
ADMIN_TXT = "Здравствуйте! Я Пётр, из компании Ромашка. Интересует размещение в чате «{чат}». Условия?"


class _U:
    def __init__(self, uid, bot=False):
        self.id, self.bot, self.is_self, self.deleted = uid, bot, False, False


class _Chan:
    def __init__(self, uid):
        self.id = uid


class _M:
    def __init__(self, mid, text="", out=False):
        self.id, self.message, self.out = mid, text, out
        self.date = NOON


def _client(entities, sent, incoming=None, send_exc=None):
    """entities: адрес → объект; incoming: user_id → список входящих _M (id растут)."""
    incoming = incoming if incoming is not None else {}

    class FC:
        async def connect(self): pass
        async def disconnect(self): pass
        async def is_user_authorized(self): return True

        async def get_entity(self, h):
            if h not in entities:
                raise ValueError("нет такого")
            return entities[h]

        async def get_messages(self, ent, ids=None, min_id=None, limit=None):
            if ids is not None:
                return _M(ids, text=[t for (u, t, i) in sent if i == ids][0], out=True)
            return [m for m in incoming.get(ent.id, []) if m.id > (min_id or 0)]

        async def send_message(self, ent, text):
            if send_exc:
                raise send_exc
            mid = 1000 + len(sent)
            sent.append((ent.id, text, mid))
            return _M(mid, text, out=True)
    return FC()


@pytest.fixture
def env(tmp_path, monkeypatch):
    real_sleep = asyncio.sleep

    async def no_sleep(s):
        await real_sleep(0)
    monkeypatch.setattr(K.asyncio, "sleep", no_sleep)
    from telethon.tl import types
    monkeypatch.setattr(types, "User", _U)
    return tmp_path, make_instance(tmp_path)


def _enable(inst, per_day=5, approved=True):
    f = inst / "profile.yaml"
    f.write_text(f.read_text(encoding="utf-8") + (
        f"\nprivate_dir: \"{(inst.parent / 'private').as_posix()}\"\n"
        "contact:\n  enabled: true\n  account: 1\n"
        f"  required_phrase: \"{PHRASE}\"\n  per_day: {per_day}\n  interval_s: [60, 60]\n  window: [10, 20]\n"),
        encoding="utf-8")
    t = inst / "templates"
    t.mkdir(exist_ok=True)
    head = "утверждено: 2026-11-30, Пётр" if approved else "утверждено: нет"
    (t / "админ.txt").write_text(f"{head}\n---\n{ADMIN_TXT}\n", encoding="utf-8")
    (t / "бот-вопрос.txt").write_text(f"{head}\n---\nСколько стоит пакет чатов?\n", encoding="utf-8")
    (t / "со-ссылкой.txt").write_text(f"{head}\n---\n{PHRASE}: смотрите t.me/x\n", encoding="utf-8")
    return P.load(inst)


def _allow(p, rows):
    d = K.contact_dir(p)
    with (d / "белый-список.csv").open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["адрес", "тип", "чат", "основание"])
        w.writerows(rows)
    return d


def _queue(tmp, rows):
    f = tmp / "очередь.csv"
    with f.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["адресат", "шаблон", "поля", "статус"])
        w.writerows(rows)
    return f


def _run(p, q, send, now=NOON):
    return asyncio.run(K.send(p, A.resolve(p, 1), q, send=send, now_fn=lambda: now))


def test_disabled_by_default(env):
    tmp, inst = env
    p = P.load(inst)
    assert p.contact is None
    with pytest.raises(P.ProfileError, match="выключен"):
        _run(p, _queue(tmp, []), send=True)


def test_profile_limits(env):
    tmp, inst = env
    f = inst / "profile.yaml"
    base = f.read_text(encoding="utf-8")
    f.write_text(base + f"\ncontact:\n  enabled: true\n  account: 1\n  required_phrase: \"{PHRASE}\"\n  per_day: 40\n",
                 encoding="utf-8")
    with pytest.raises(P.ProfileError, match="per_day"):
        P.load(inst)
    f.write_text(base + f"\ncontact:\n  enabled: true\n  account: 1\n  required_phrase: \"{PHRASE}\"\n"
                 "  repeat_after_days: 1\n", encoding="utf-8")
    with pytest.raises(P.ProfileError, match="repeat_after_days"):
        P.load(inst)


def test_dry_run_sends_nothing(env, monkeypatch):
    tmp, inst = env
    p = _enable(inst)
    _allow(p, [["@adm_a", "админ", "Чат А", "реклама — пишите"]])
    sent = []
    monkeypatch.setattr(collect, "client", lambda acc: _client({"adm_a": _U(11)}, sent))
    q = _queue(tmp, [["@adm_a", "админ", "чат=Чат А", "отправить"]])
    assert _run(p, q, send=False) == 0
    assert sent == [] and K.journal(K.contact_dir(p)) == []


def test_allowlist_kind_template_and_fields(env, monkeypatch):
    tmp, inst = env
    p = _enable(inst)
    d = _allow(p, [["@adm_a", "админ", "", ""], ["@fake_bot", "бот", "", ""], ["@real_bot", "админ", "", ""],
                   ["@chan", "админ", "", ""], ["@adm_b", "админ", "", ""]])
    sent = []
    ents = {"adm_a": _U(11), "fake_bot": _U(12), "real_bot": _U(13, bot=True), "chan": _Chan(14), "adm_b": _U(15),
            "stranger": _U(16)}
    monkeypatch.setattr(collect, "client", lambda acc: _client(ents, sent))
    q = _queue(tmp, [["@stranger", "админ", "чат=Х", "отправить"],      # нет в списке
                     ["@fake_bot", "бот-вопрос", "", "отправить"],      # в списке бот, а это человек
                     ["@real_bot", "админ", "чат=Х", "отправить"],      # в списке админ, а это бот
                     ["@chan", "админ", "чат=Х", "отправить"],          # канал
                     ["@adm_b", "админ", "", "отправить"],              # поле {чат} не заполнено
                     ["@adm_b", "со-ссылкой", "", "отправить"],         # ссылка
                     ["@adm_b", "нет-такого", "", "отправить"],         # нет шаблона
                     ["@adm_a", "админ", "чат=Чат А", "отправить"],     # годно
                     ["@adm_a", "админ", "чат=Чат А", "черновик"]])     # не одобрено человеком
    assert _run(p, q, send=True) == 0
    assert [(u, t) for u, t, _ in sent] == [(11, ADMIN_TXT.replace("{чат}", "Чат А"))]
    outs = [r["исход"] for r in K.journal(d)]
    assert any("белом списке" in x for x in outs) and any("это человек" in x for x in outs)
    assert any("это бот" in x for x in outs) and any("канал" in x for x in outs)
    assert any("не заполнены" in x for x in outs) and any("ссылка" in x for x in outs)
    assert any("нет шаблона" in x for x in outs) and outs.count("отправлено") == 1


def test_unapproved_template_refused(env, monkeypatch):
    tmp, inst = env
    p = _enable(inst, approved=False)
    d = _allow(p, [["@adm_a", "админ", "", ""]])
    sent = []
    monkeypatch.setattr(collect, "client", lambda acc: _client({"adm_a": _U(11)}, sent))
    q = _queue(tmp, [["@adm_a", "админ", "чат=А", "отправить"]])
    assert _run(p, q, send=False) == 0                    # сухой прогон показывает текст, ничего не пишет
    assert sent == [] and K.journal(d) == []
    assert _run(p, q, send=True) == 0
    assert sent == [] and "не утверждён" in K.journal(d)[-1]["исход"]


def test_daily_limit_counts_new_addressees(env, monkeypatch):
    tmp, inst = env
    p = _enable(inst, per_day=2)
    _allow(p, [[f"@adm_{i}", "админ", "", ""] for i in range(5)])
    sent = []
    monkeypatch.setattr(collect, "client", lambda acc: _client({f"adm_{i}": _U(100 + i) for i in range(5)}, sent))
    q = _queue(tmp, [[f"@adm_{i}", "админ", f"чат=Ч{i}", "отправить"] for i in range(5)])
    _run(p, q, send=True)
    assert len(sent) == 2
    _run(p, q, send=True)
    assert len(sent) == 2
    _run(p, q, send=True, now=NOON + dt.timedelta(days=1))
    assert len(sent) == 4


def test_admin_repeat_rules(env, monkeypatch):
    tmp, inst = env
    p = _enable(inst)
    t = inst / "templates"
    (t / "напоминание.txt").write_text(f"утверждено: 2026-11-30, Пётр\n---\n{PHRASE}: напомню о вопросе\n",
                                       encoding="utf-8")
    _allow(p, [["@adm_a", "админ", "", ""], ["@adm_b", "админ", "", ""]])
    sent, inc = [], {}
    monkeypatch.setattr(collect, "client", lambda acc: _client({"adm_a": _U(11), "adm_b": _U(12)}, sent, inc))
    first = _queue(tmp, [["@adm_a", "админ", "чат=А", "отправить"], ["@adm_b", "админ", "чат=Б", "отправить"]])
    _run(p, first, send=True)
    assert len(sent) == 2
    inc[12] = [_M(5000, "Цена 1000")]                        # adm_b ответил
    again = _queue(tmp, [["@adm_a", "напоминание", "", "отправить"], ["@adm_b", "напоминание", "", "отправить"]])
    _run(p, again, send=True, now=NOON + dt.timedelta(days=1))
    assert len(sent) == 2                                     # раньше 3 дней — нельзя
    _run(p, again, send=True, now=NOON + dt.timedelta(days=4))
    assert [u for u, _, _ in sent] == [11, 12, 11]            # adm_b ответил — второе касание не уходит


def test_first_touch_to_admin_is_short(env, monkeypatch):
    tmp, inst = env
    p = _enable(inst)
    t = inst / "templates"
    long_txt = f"Здравствуйте! Я Пётр, {PHRASE}. " + "Расскажу подробно о нашем предложении. " * 9
    assert len(long_txt) > 300
    (t / "длинный.txt").write_text(f"утверждено: 2026-12-01, Пётр\n---\n{long_txt}\n", encoding="utf-8")
    d = _allow(p, [["@adm_a", "админ", "", ""]])
    sent, inc = [], {}
    monkeypatch.setattr(collect, "client", lambda acc: _client({"adm_a": _U(11)}, sent, inc))
    _run(p, _queue(tmp, [["@adm_a", "длинный", "", "отправить"]]), send=True)
    assert sent == [] and "первое касание длиннее 300" in K.journal(d)[-1]["исход"]
    _run(p, _queue(tmp, [["@adm_a", "админ", "чат=А", "отправить"]]), send=True)
    assert len(sent) == 1                                     # короткий вопрос уходит
    _run(p, _queue(tmp, [["@adm_a", "длинный", "", "отправить"]]), send=True, now=NOON + dt.timedelta(days=4))
    assert len(sent) == 2                                     # не первое касание — потолок max_chars
    f = inst / "profile.yaml"
    f.write_text(f.read_text(encoding="utf-8") + "  first_max_chars: 50\n", encoding="utf-8")
    with pytest.raises(P.ProfileError, match="first_max_chars"):
        P.load(inst)


def test_bot_next_only_after_answer(env, monkeypatch):
    tmp, inst = env
    p = _enable(inst)
    _allow(p, [["@net_bot", "бот", "сеть", "бот по рекламе"]])
    sent, inc = [], {}
    monkeypatch.setattr(collect, "client", lambda acc: _client({"net_bot": _U(21, bot=True)}, sent, inc))
    q = _queue(tmp, [["@net_bot", "/start", "", "отправить"], ["@net_bot", "бот-вопрос", "", "отправить"]])
    _run(p, q, send=True)
    assert [t for _, t, _ in sent] == ["/start"]              # одно сообщение боту за прогон
    _run(p, q, send=True)
    assert len(sent) == 1                                     # бот не ответил — вопрос не уходит
    inc[21] = [_M(1500, "Что рекламируете?")]
    _run(p, q, send=True)
    assert [t for _, t, _ in sent] == ["/start", "Сколько стоит пакет чатов?"]
    _run(p, q, send=True)
    assert len(sent) == 2                                     # всё отправлено — повтора нет


def test_stop_flag_window_and_fresh_stop(env, monkeypatch):
    tmp, inst = env
    p = _enable(inst)
    _allow(p, [["@adm_a", "админ", "", ""]])
    sent = []
    monkeypatch.setattr(collect, "client", lambda acc: _client({"adm_a": _U(11)}, sent))
    q = _queue(tmp, [["@adm_a", "админ", "чат=А", "отправить"]])
    K.set_stop(p, "тест")
    assert _run(p, q, send=True) == 2 and sent == []
    K.clear_stop(p)
    night = dt.datetime(2026, 12, 1, 20, 0, tzinfo=dt.timezone.utc)
    assert _run(p, q, send=True, now=night) == 2 and sent == []
    stops.record(p, 1, "PeerFlood — Telegram ограничил аккаунт")
    assert _run(p, q, send=True) == 2 and sent == []


def test_peer_flood_stops(env, monkeypatch):
    from telethon import errors
    tmp, inst = env
    p = _enable(inst)
    _allow(p, [["@adm_a", "админ", "", ""]])
    exc = errors.PeerFloodError(request=None)
    monkeypatch.setattr(collect, "client", lambda acc: _client({"adm_a": _U(11)}, [], send_exc=exc))
    with pytest.raises(stops.StopSignal):
        _run(p, _queue(tmp, [["@adm_a", "админ", "чат=А", "отправить"]]), send=True)


def test_inbox_records_and_opt_out(env, monkeypatch):
    tmp, inst = env
    p = _enable(inst)
    d = _allow(p, [["@adm_a", "админ", "", ""]])
    K._append(d / "журнал-отправок.jsonl", {"аккаунт": 1, "адрес": "adm_a", "шаблон": "админ",
                                             "исход": "отправлено", "наше": 1000, "время": NOON.isoformat()})
    inc = {11: [_M(1001, "Не пишите мне, это спам")]}
    monkeypatch.setattr(collect, "client", lambda acc: _client({"adm_a": _U(11)}, [], inc))
    assert asyncio.run(K.inbox(p, A.resolve(p, 1))) == 0
    assert "adm_a" in K.blocked(d) and len(K._jsonl(d / "ответы.jsonl")) == 1


def test_inbox_reads_dialogs_started_by_hand(env, monkeypatch):
    """Диалог, начатый человеком руками: адресат белого списка без записи в журнале ловца — читается; наше сообщение —
    в ручные-отправки.jsonl, ответ — в ответы.jsonl; журнал отправок ловца не меняется; без диалога — пропуск."""
    tmp, inst = env
    p = _enable(inst)
    d = _allow(p, [["@adm_a", "админ", "", ""], ["@adm_b", "админ", "", ""]])
    inc = {11: [_M(5, "Здравствуйте! Я из компании Ромашка…", out=True), _M(6, "Пост 1 000 ₽. Какой ЖК?")]}
    sent: list = []
    monkeypatch.setattr(collect, "client", lambda acc: _client({"adm_a": _U(11), "adm_b": _U(12)}, sent, inc))
    assert asyncio.run(K.inbox(p, A.resolve(p, 1))) == 0
    assert asyncio.run(K.inbox(p, A.resolve(p, 1))) == 0          # повтор не дублирует
    man = K._jsonl(d / "ручные-отправки.jsonl")
    ans = K._jsonl(d / "ответы.jsonl")
    assert [(r["адрес"], r["id"]) for r in man] == [("adm_a", 5)]
    assert [(r["адрес"], r["id"]) for r in ans] == [("adm_a", 6)]
    assert sent == [] and not (d / "журнал-отправок.jsonl").exists()
