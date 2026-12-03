"""Тесты ответов в начатых диалогах — contact-reply (дополнение ADR-0010 от 02.12.2026): только тому, кто ответил;
новым — никогда; утверждённый текст (хэш) или утверждённый шаблон; одно наше на одно входящее; ссылки только по
разрешению; свой стоп-кран; стоп-сигнал останавливает всё; лимиты в сутки и в час с ручными сообщениями;
сухой прогон ничего не пишет. Сеть не нужна."""
from __future__ import annotations

import asyncio
import csv
import datetime as dt

import pytest
from telethon import errors

from lead_catcher import accounts as A
from lead_catcher import collect, contact as K, profile as P, reply as R, stops
from lead_catcher.tests.test_contact import NOON, _U, _allow, _enable, env  # noqa: F401 — фикстура env


class _Msg:
    def __init__(self, mid, text="", out=False, date=NOON):
        self.id, self.message, self.out, self.date = mid, text, out, date


def _client(entities, dialogs, sent, send_exc=None, read_exc=None):
    """dialogs: user_id → список _Msg; отправленное добавляется в диалог (как в Telegram)."""
    class FC:
        async def connect(self): pass
        async def disconnect(self): pass
        async def is_user_authorized(self): return True

        async def get_entity(self, h):
            if h not in entities:
                raise ValueError("нет такого")
            return entities[h]

        async def get_messages(self, ent, ids=None, min_id=None, limit=None):
            msgs = dialogs.setdefault(ent.id, [])
            if ids is not None:
                return next((m for m in msgs if m.id == ids), None)
            if read_exc:
                raise read_exc
            return sorted(msgs, key=lambda m: -m.id)[: limit or 100]

        async def send_message(self, ent, text):
            if send_exc:
                raise send_exc
            msgs = dialogs.setdefault(ent.id, [])
            m = _Msg(max([x.id for x in msgs], default=0) + 1, text, out=True)
            msgs.append(m)
            sent.append((ent.id, text))
            return m
    return FC()


def _reply_on(inst, extra=""):
    f = inst / "profile.yaml"
    f.write_text(f.read_text(encoding="utf-8") + "  reply:\n    enabled: true\n    interval_s: [60, 60]\n" + extra,
                 encoding="utf-8")
    return P.load(inst)


def _q(tmp, rows):
    f = tmp / "ответы.csv"
    with f.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(R.COLUMNS)
        for r in rows:
            w.writerow([r.get(c, "") for c in R.COLUMNS])
    return f


def _row(addr, text, status="отправить", who="Пётр", h=None, **kw):
    return {"адресат": addr, "текст": text, "хэш": R.text_hash(text) if h is None else h, "статус": status,
            "утвердил": who, **kw}


def _go(p, q, send, now=NOON):
    return asyncio.run(R.reply(p, A.resolve(p, 1), q, send=send, now_fn=lambda: now))


ALLOW = [["@adm_a", "админ", "", ""], ["@adm_b", "админ", "", ""], ["@adm_c", "админ", "", ""],
         ["@bot_x", "бот", "", ""]]
ENT = {"adm_a": _U(11), "adm_b": _U(12), "adm_c": _U(13), "bot_x": _U(14, bot=True), "stranger": _U(15)}


def _dialogs():
    return {11: [_Msg(5, "наш вопрос", out=True), _Msg(6, "Сколько участников нужно?")],   # ответил — можно
            12: [_Msg(5, "наш вопрос", out=True)],                                         # молчит — нельзя
            13: [_Msg(5, "вопрос", out=True), _Msg(6, "ответ"), _Msg(7, "наше вручную", out=True)],  # уже ответили
            14: [_Msg(5, "/start", out=True), _Msg(6, "Что рекламируете?")],
            15: [_Msg(6, "привет")]}


def test_dry_run_sends_nothing_and_explains(env, monkeypatch, capsys):
    tmp, inst = env
    p = _enable(inst)
    d = _allow(p, ALLOW)
    sent: list = []
    dialogs = _dialogs()
    monkeypatch.setattr(collect, "client", lambda acc: _client(ENT, dialogs, sent))
    q = _q(tmp, [_row("@adm_a", "Около 5 тысяч."), _row("@adm_b", "Текст"), _row("@stranger", "Текст"),
                 _row("@adm_c", "Текст"), _row("@bot_x", "Бризеры", h="000000000000")])
    raw = q.read_bytes()
    assert _go(p, q, send=False) == 0
    out = capsys.readouterr().out
    assert "отправил бы" in out and "нет входящих" in out and "нет в белом списке" in out
    assert "уже ответили" in out and "хэш" in out
    assert sent == [] and q.read_bytes() == raw and not (d / R.JOURNAL).exists()


def test_send_needs_reply_enabled(env, monkeypatch):
    tmp, inst = env
    p = _enable(inst)
    _allow(p, ALLOW)
    sent: list = []
    monkeypatch.setattr(collect, "client", lambda acc: _client(ENT, _dialogs(), sent))
    assert _go(p, _q(tmp, [_row("@adm_a", "Около 5 тысяч.")]), send=True) == 2 and sent == []


def test_send_only_to_who_answered_once_per_incoming(env, monkeypatch):
    tmp, inst = env
    _enable(inst)
    p = _reply_on(inst)
    d = _allow(p, ALLOW)
    sent: list = []
    dialogs = _dialogs()
    monkeypatch.setattr(collect, "client", lambda acc: _client(ENT, dialogs, sent))
    q = _q(tmp, [_row("@adm_a", "Около 5 тысяч."), _row("@adm_a", "И ещё одно"), _row("@adm_b", "Текст")])
    assert _go(p, q, send=True) == 0
    assert sent == [(11, "Около 5 тысяч.")]
    rows = R.read_rows(q)
    assert [r["статус"] for r in rows] == ["отправлено", "отказ", "отказ"]
    assert "одно сообщение на одно входящее" in rows[1]["ошибка"] and "нет входящих" in rows[2]["ошибка"]
    j = [x for x in K._jsonl(d / R.JOURNAL) if x["исход"] == "отправлено"]
    assert len(j) == 1 and j[0]["текст_хэш"] == R.text_hash("Около 5 тысяч.") and j[0]["ответ_на"] == 6
    assert not (d / "журнал-отправок.jsonl").exists()          # журнал первых касаний не тронут
    assert asyncio.run(K.inbox(p, A.resolve(p, 1))) == 0       # ответ ловца — не «ручной»
    assert not [x for x in K._jsonl(d / "ручные-отправки.jsonl") if x["адрес"] == "adm_a" and x["id"] == j[0]["наше"]]
    q2 = _q(tmp, [_row("@adm_a", "Повтор")])                   # следующий прогон: ждём нового входящего
    assert _go(p, q2, send=True, now=NOON + dt.timedelta(hours=2)) == 0
    assert len(sent) == 1 and "уже ответили" in R.read_rows(q2)[0]["ошибка"]


def test_approval_hash_links_and_who(env, monkeypatch):
    tmp, inst = env
    _enable(inst)
    p = _reply_on(inst)
    _allow(p, ALLOW)
    sent: list = []
    dialogs = _dialogs()
    monkeypatch.setattr(collect, "client", lambda acc: _client(ENT, dialogs, sent))
    edited = _row("@adm_a", "Около 5 тысяч.")
    edited["текст"] = "Около 6 тысяч."                         # правка после утверждения
    q = _q(tmp, [edited, _row("@bot_x", "Смотрите t.me/x"), _row("@adm_a", "Около 5 тысяч.", who="")])
    assert _go(p, q, send=True) == 0
    errs = [r["ошибка"] for r in R.read_rows(q)]
    assert "хэш" in errs[0] and "ссылка" in errs[1] and "утвердил" in errs[2] and sent == []
    q2 = _q(tmp, [_row("@bot_x", "Смотрите t.me/x", ссылки="да")])
    assert _go(p, q2, send=True) == 0 and sent == [(14, "Смотрите t.me/x")]


def test_approved_reply_template_goes_without_row_approval(env, monkeypatch):
    tmp, inst = env
    _enable(inst)
    p = _reply_on(inst)
    _allow(p, ALLOW)
    tdir = inst / "templates" / "ответы"
    tdir.mkdir(parents=True)
    (tdir / "что-рекламируем.txt").write_text("утверждено: 2026-12-02, Пётр\nагенту: да\n---\nБризеры для квартир.\n",
                                              encoding="utf-8")
    (tdir / "без-метки.txt").write_text("утверждено: 2026-12-02, Пётр\n---\nЕщё факт.\n", encoding="utf-8")
    (tdir / "оплата.txt").write_text("черновик: ждёт утверждения\n---\nКак оплатить?\n", encoding="utf-8")
    sent: list = []
    dialogs = _dialogs()
    monkeypatch.setattr(collect, "client", lambda acc: _client(ENT, dialogs, sent))
    q = _q(tmp, [{"адресат": "@bot_x", "шаблон": "что-рекламируем", "статус": "отправить"},
                 {"адресат": "@adm_a", "шаблон": "оплата", "статус": "отправить"},
                 {"адресат": "@adm_a", "шаблон": "без-метки", "статус": "отправить"}])
    assert _go(p, q, send=True) == 0
    rows = R.read_rows(q)
    assert sent == [(14, "Бризеры для квартир.")] and rows[0]["статус"] == "отправлено"
    assert "не утверждён" in rows[1]["ошибка"]
    assert rows[2]["статус"] == R.OWNER and "агенту" in rows[2]["ошибка"]


def test_own_stop_flag_and_new_contacts_flag(env, monkeypatch):
    tmp, inst = env
    _enable(inst)
    p = _reply_on(inst)
    d = _allow(p, ALLOW)
    sent: list = []
    dialogs = _dialogs()
    monkeypatch.setattr(collect, "client", lambda acc: _client(ENT, dialogs, sent))
    K.set_stop(p, "новым не пишем")                            # стоп новых адресатов ответы не держит
    assert _go(p, _q(tmp, [_row("@adm_a", "Около 5 тысяч.")]), send=True) == 0 and len(sent) == 1
    R.set_reply_stop(p, "пауза")
    assert _go(p, _q(tmp, [_row("@bot_x", "Бризеры")]), send=True) == 2 and len(sent) == 1
    assert _go(p, _q(tmp, [_row("@bot_x", "Бризеры")]), send=False) == 0 and len(sent) == 1   # сухой — читает
    assert "снят" in R.clear_reply_stop(p) and K.stop_flag(d).exists()


@pytest.mark.parametrize("exc", [errors.PeerFloodError(request=None), errors.FloodWaitError(request=None, capture=7)])
def test_any_flood_stops_everything(env, monkeypatch, exc):
    tmp, inst = env
    _enable(inst)
    p = _reply_on(inst)
    d = _allow(p, ALLOW)
    monkeypatch.setattr(collect, "client", lambda acc: _client(ENT, _dialogs(), [], send_exc=exc))
    with pytest.raises(stops.StopSignal):
        _go(p, _q(tmp, [_row("@adm_a", "Около 5 тысяч.")]), send=True)
    assert K.stop_flag(d).exists() and K.reply_flag(d).exists()
    assert A.last_stop(p, 1) is not None


def test_limits_count_replies_not_manual(env, monkeypatch):
    tmp, inst = env
    _enable(inst)
    p = _reply_on(inst, "    per_hour: 1\n")
    d = _allow(p, ALLOW)
    ago = (NOON - dt.timedelta(minutes=10)).isoformat()
    K._append(d / "ручные-отправки.jsonl", {"адрес": "adm_c", "id": 7, "дата": ago, "текст": "вручную"})
    sent: list = []
    monkeypatch.setattr(collect, "client", lambda acc: _client(ENT, _dialogs(), sent))
    q = _q(tmp, [_row("@adm_a", "Около 5 тысяч.")])
    assert _go(p, q, send=True) == 0 and len(sent) == 1        # ручные в лимит ответов не входят
    q2 = _q(tmp, [_row("@bot_x", "Бризеры")])
    assert _go(p, q2, send=True) == 0
    r = R.read_rows(q2)[0]
    assert len(sent) == 1 and r["статус"] == "отправить" and "лимит в час 1" in r["ошибка"]


@pytest.mark.parametrize("text,why", [
    ("Берём 10 групп?", "обязательства"), ("Пришлите счёт?", "обязательства"), ("Можно с erid?", "обязательства"),
    ("Сколько стоит 1 000 ₽ пакет?", "сумма"), ("Смотрите t.me/x?", "ссылка"), ("Спасибо, понятно.", "вопросом"),
    ("Сколько участников? " * 20, "длиннее")])
def test_agent_rule_text_check(text, why):
    assert why in (R.agent_problem(text, facts_template=False) or "")


def test_agent_rule_sends_questions_and_calls_owner(env, monkeypatch):
    tmp, inst = env
    _enable(inst)
    p = _reply_on(inst)
    _allow(p, ALLOW)
    sent: list = []
    monkeypatch.setattr(collect, "client", lambda acc: _client(ENT, _dialogs(), sent))
    agent = "агент по правилу 02.12"
    q = _q(tmp, [_row("@bot_x", "Оплатим по счёту?", who=agent),
                 _row("@adm_a", "Сколько в каждом чате участников?", who=agent)])
    assert _go(p, q, send=True) == 0
    rows = R.read_rows(q)
    assert rows[0]["статус"] == R.OWNER and "обязательства" in rows[0]["ошибка"]
    assert rows[1]["статус"] == "отправлено" and sent == [(11, "Сколько в каждом чате участников?")]


@pytest.mark.parametrize("texts,only", [
    (["Добрый день"], True), (["Здравствуйте!", "да?"], True), (["привет 👋"], True), ([], True),
    (["Добрый день", "Пост 1000 ₽"], False), (["Добрый день. Что рекламируете?"], False),
    (["Здравствуйте. Реклама только в чате барахолка"], False)])
def test_greeting_only(texts, only):
    assert R.greeting_only([_Msg(i + 1, t) for i, t in enumerate(texts)]) is only


def test_agent_rule_waits_for_substance_after_greeting(env, monkeypatch):
    """1.14.0, правило 03.12: на одно приветствие агент не отвечает — строка ждёт; человек может ответить сам."""
    tmp, inst = env
    _enable(inst)
    p = _reply_on(inst)
    _allow(p, ALLOW)
    sent: list = []
    dl = _dialogs()
    dl[11] = [_Msg(5, "наш вопрос", out=True), _Msg(6, "Добрый день!")]
    monkeypatch.setattr(collect, "client", lambda acc: _client(ENT, dl, sent))
    q = _q(tmp, [_row("@adm_a", "Подскажите условия размещения?", who="агент по правилу 02.12")])
    assert _go(p, q, send=True) == 0
    row = R.read_rows(q)[0]
    assert sent == [] and row["статус"] == "отправить" and "без сути" in row["ошибка"]
    dl[11].append(_Msg(7, "Пост 1000 ₽, закреп 3000 ₽"))
    assert _go(p, q, send=True) == 0
    assert sent == [(11, "Подскажите условия размещения?")]
    q2 = _q(tmp, [_row("@adm_b", "Ответ человека", who="Пётр")])   # строка, утверждённая человеком, — без проверки
    dl[12].append(_Msg(6, "Привет"))
    assert _go(p, q2, send=True) == 0 and sent[-1] == (12, "Ответ человека")


def test_text_already_sent_by_hand_is_not_repeated(env, monkeypatch):
    tmp, inst = env
    _enable(inst)
    p = _reply_on(inst)
    _allow(p, ALLOW)
    sent: list = []
    dialogs = _dialogs()
    dialogs[11] = [_Msg(5, "Сколько участников?", out=True), _Msg(6, "Около 5 тысяч")]
    monkeypatch.setattr(collect, "client", lambda acc: _client(ENT, dialogs, sent))
    q = _q(tmp, [_row("@adm_a", "Сколько участников?")])
    assert _go(p, q, send=True) == 0
    assert sent == [] and "уже отправлен" in R.read_rows(q)[0]["ошибка"]


def test_profile_limits_validated(env):
    tmp, inst = env
    _enable(inst)
    with pytest.raises(P.ProfileError, match="per_hour"):
        _reply_on(inst, "    per_hour: 50\n")


def test_fresh_stop_holds_new_contacts_not_replies(env, monkeypatch):
    """С 1.10.1: суточная пауза после стопа номера держит только contact-send; ответ тому, кто пишет сам, уходит."""
    tmp, inst = env
    _enable(inst)
    p = _reply_on(inst)
    _allow(p, ALLOW)
    stops.record(p, 1, "PeerFlood — Telegram ограничил аккаунт")
    sent: list = []
    monkeypatch.setattr(collect, "client", lambda acc: _client(ENT, _dialogs(), sent))
    assert _go(p, _q(tmp, [_row("@adm_a", "Около 5 тысяч.")]), send=True) == 0 and len(sent) == 1
