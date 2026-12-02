"""Контакт с администраторами и рекламными ботами чатов (ADR-0010). Выключено по умолчанию.

Чем отличается от `reply` (ADR-0009): адресат — не автор сообщения в группе, а контакт «по рекламе» из описания
группы или рекламный бот чата. Поэтому защиты другие, и все они в коде:
- работает только при `contact.enabled: true` в профиле и при private_dir вне git;
- адресат — только из белого списка (`контакты/белый-список.csv` в private_dir), который ведёт человек; тип в списке
  («админ» / «бот») сверяется с Telegram: человеку под видом бота и боту под видом человека — отказ; группы и каналы —
  всегда отказ; списка «всем из базы» нет;
- текст — только из шаблона экземпляра с первой строкой «утверждено: ГГГГ-ММ-ДД, <кто>»; подстановка — только
  известных полей ({чат}, {чаты}); ссылок нет; длина до max_chars; админу — с фразой «кто пишет»; первое касание
  администратора — не длиннее first_max_chars (300): короткий вопрос, подробности — после ответа;
- строку очереди со статусом «отправить» ставит человек; без флага --send — сухой прогон;
- новых адресатов в сутки — per_day (1–15); случайная пауза; окно часов; админу — не больше max_touches касаний и
  повтор не раньше repeat_after_days дней и только если он не ответил; боту — следующее сообщение только после его
  ответа и не больше bot_max_messages за диалог;
- стоп-кран: `contact-stop` пишет флаг, любой прогон отказывает до `contact-resume`; стоп-сигнал Telegram — стоп
  прогона и запись в stops.jsonl; свежий стоп номера (24 ч) — отправка не начинается; номер сам не переключается;
- кнопки ботов не нажимаются (оплата, ссылки) — в этом выпуске только текст;
- ответ «не пишите» — адресат в стоп-лист навсегда.
Белый список, очередь, журнал и ответы — в private_dir/контакты (вне git): там адреса людей.
"""
from __future__ import annotations

import asyncio
import csv
import datetime as dt
import hashlib
import json
import random
import re
from pathlib import Path

from lead_catcher.accounts import Account
from lead_catcher.outreach import NOT_DELIVERED, OPT_OUT_RX, fresh_stop
from lead_catcher.profile import Profile, ProfileError
from lead_catcher.redact import clean
from lead_catcher.stops import MAX_WAIT_S, classify, stop

SEND_STATUS = "отправить"
DRAFT_STATUS = "черновик"
KINDS = ("админ", "бот")
FIELDS = ("чат", "чаты")
START = "/start"
APPROVED_RX = re.compile(r"^утверждено:\s*(\d{4}-\d{2}-\d{2}),\s*(\S.*)$")
LINK_RX = re.compile(r"https?://|t\.me/|www\.", re.I)


# --- папки и файлы ---------------------------------------------------------------------------------------------

def cfg(p: Profile):
    if p.contact is None:
        raise ProfileError("контакт выключен: в профиле нет contact.enabled: true (решение человека)")
    return p.contact


def contact_dir(p: Profile) -> Path:
    from lead_catcher.onboard import _ignored, _in_git

    if p.private_dir is None:
        raise ProfileError("в профиле нет private_dir — белый список и журнал хранить некуда (нужна папка вне git)")
    d = p.private_dir / "контакты"
    d.mkdir(parents=True, exist_ok=True)
    repo = _in_git(d.resolve())
    if repo is not None and not _ignored(repo, d.resolve() / "probe.jsonl"):
        raise ProfileError(f"private_dir {p.private_dir} внутри git-репозитория {repo} и не закрыта .gitignore")
    return d


def norm(handle: str) -> str:
    h = handle.strip()
    h = re.sub(r"^(?:https?://)?(?:t\.me|telegram\.me)/", "", h)
    return h.lstrip("@").split("/")[0].lower()


def _csv(f: Path) -> list[dict]:
    if not f.is_file():
        return []
    with f.open(encoding="utf-8-sig", newline="") as fh:
        return [{(k or "").strip(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(fh, delimiter=";")]


def allowlist(d: Path) -> dict[str, dict]:
    """белый-список.csv: адрес;тип;чат;основание. Тип — «админ» или «бот»."""
    out = {}
    for r in _csv(d / "белый-список.csv"):
        h, kind = norm(r.get("адрес", "")), r.get("тип", "").lower()
        if not h:
            continue
        if kind not in KINDS:
            raise ProfileError(f"белый список: у {h!r} тип {kind!r} — нужен «админ» или «бот»")
        out[h] = {"тип": kind, "чат": r.get("чат", ""), "основание": r.get("основание", "")}
    return out


def read_queue(f: Path, statuses: tuple[str, ...]) -> list[dict]:
    """CSV «;»: адресат;шаблон;поля;статус. Поля — «чат=…|чаты=…»."""
    return [r for r in _csv(f) if r.get("статус", "").lower() in statuses]


def parse_fields(s: str) -> dict[str, str]:
    out = {}
    for part in filter(None, (x.strip() for x in (s or "").split("|"))):
        k, sep, v = part.partition("=")
        if not sep:
            raise ValueError(f"поле {part!r} — нужно имя=значение")
        out[k.strip()] = v.strip()
    return out


def load_template(p: Profile, name: str) -> tuple[str | None, str, bool]:
    """(текст, причина отказа, утверждён ли). Первая строка — «утверждено: ГГГГ-ММ-ДД, кто»; затем «---» и текст.
    Неутверждённый шаблон отправка не берёт; сухой прогон показывает его текст с пометкой."""
    if name.strip() == START:
        return START, "", True
    tdir = cfg(p).templates
    f = (tdir / f"{name}.txt").resolve()
    if tdir.resolve() not in f.parents or not f.is_file():
        return None, f"нет шаблона {name!r} в {tdir}", False
    raw = f.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    head, sep, body = raw.partition("\n---\n")
    if not sep:
        return None, f"шаблон {name!r}: нет строки «---» после заголовка", False
    ok = bool(APPROVED_RX.match(head.strip().splitlines()[0] if head.strip() else ""))
    return body.strip(), "" if ok else f"шаблон {name!r} не утверждён (нет строки «утверждено: ГГГГ-ММ-ДД, кто»)", ok


def render(body: str, fields: dict[str, str]) -> tuple[str | None, str]:
    unknown = set(re.findall(r"\{(\w+)\}", body)) - set(FIELDS)
    if unknown:
        return None, f"в шаблоне неизвестные поля {sorted(unknown)}"
    extra = set(fields) - set(FIELDS)
    if extra:
        return None, f"в очереди неизвестные поля {sorted(extra)}"
    need = set(re.findall(r"\{(\w+)\}", body))
    miss = need - {k for k, v in fields.items() if v}
    if miss:
        return None, f"не заполнены поля {sorted(miss)}"
    return re.sub(r"\{(\w+)\}", lambda m: fields[m.group(1)], body), ""


def text_problem(o, kind: str, text: str) -> str | None:
    t = (text or "").strip()
    if not t:
        return "пустой текст"
    if t == START:
        return None if kind == "бот" else "/start — только боту"
    if LINK_RX.search(t):
        return "ссылка в сообщении"
    if len(t) > o.max_chars:
        return f"длиннее {o.max_chars} знаков"
    if kind == "админ" and o.required_phrase.lower() not in t.lower():
        return "нет фразы «кто пишет»"
    return None


def _jsonl(f: Path) -> list[dict]:
    if not f.is_file():
        return []
    out = []
    for line in f.read_text(encoding="utf-8").splitlines():
        try:
            out.append(json.loads(line))
        except ValueError:
            continue
    return out


def _append(f: Path, rec: dict) -> None:
    with f.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


def journal(d: Path) -> list[dict]:
    return _jsonl(d / "журнал-отправок.jsonl")


def blocked(d: Path) -> set[str]:
    return {r["адрес"] for r in _jsonl(d / "не-писать.jsonl") if r.get("адрес")}


def add_blocked(d: Path, handle: str, why: str) -> None:
    _append(d / "не-писать.jsonl", {"адрес": handle, "причина": why,
                                    "время": dt.datetime.now().isoformat(timespec="seconds")})


def stop_flag(d: Path) -> Path:
    return d / "стоп.flag"


def set_stop(p: Profile, why: str) -> str:
    f = stop_flag(contact_dir(p))
    f.write_text(f"{dt.datetime.now().isoformat(timespec='seconds')} {why}\n", encoding="utf-8")
    return f"стоп-кран включён: {f}. Снять — contact-resume (решение человека)."


def clear_stop(p: Profile) -> str:
    f = stop_flag(contact_dir(p))
    if not f.exists():
        return "стоп-крана нет"
    f.unlink()
    return "стоп-кран снят"


def reply_flag(d: Path) -> Path:
    """Стоп-кран ответов (contact-reply) — свой, отдельно от стоп-крана новых адресатов."""
    return d / "стоп-ответы.flag"


def stop_all(p: Profile, account: int, kind: str, detail: str = ""):
    """Стоп-сигнал Telegram останавливает всё: запись в stops.jsonl и оба стоп-крана (новые адресаты и ответы).
    Снять — только человеку: contact-resume и contact-reply-resume."""
    sig = stop(p, account, kind, detail)
    d = contact_dir(p)
    line = f"{dt.datetime.now().isoformat(timespec='seconds')} авто: {kind} (№{account})\n"
    for f in (stop_flag(d), reply_flag(d)):
        if not f.exists():
            f.write_text(line, encoding="utf-8")
    return sig


# --- время и лимиты --------------------------------------------------------------------------------------------

def local_now(o, now: dt.datetime) -> dt.datetime:
    return now.astimezone(dt.timezone(dt.timedelta(hours=o.utc_offset_hours)))


def in_window(o, now: dt.datetime) -> bool:
    return o.window[0] <= local_now(o, now).hour < o.window[1]


def sent_rows(jr: list[dict], handle: str) -> list[dict]:
    return [r for r in jr if r.get("адрес") == handle and r.get("исход") == "отправлено"]


def new_today(jr: list[dict], account: int, o, now: dt.datetime) -> int:
    """Новых адресатов за местные сутки: первое «отправлено» адресату пришлось на сегодня."""
    day = local_now(o, now).date().isoformat()
    first: dict[str, str] = {}
    for r in jr:
        if r.get("исход") == "отправлено" and r.get("аккаунт") == account:
            first.setdefault(r["адрес"], str(r.get("время_местное", ""))[:10])
    return sum(1 for v in first.values() if v == day)


def _short(h: str) -> str:
    return "@" + h[:3] + "…" if len(h) > 3 else "@" + h


# --- отправка --------------------------------------------------------------------------------------------------

async def _entity(c, p: Profile, acc: Account, handle: str, strict: bool = False):
    """strict — любое ожидание FloodWait — стоп (так в ответах: contact-reply)."""
    from telethon.errors import FloodWaitError, RPCError

    try:
        return await c.get_entity(handle), ""
    except FloodWaitError as e:
        if strict or e.seconds > MAX_WAIT_S:
            raise stop_all(p, acc.number, classify(e) or f"ожидание {e.seconds} с", "FloodWaitError")
        await asyncio.sleep(e.seconds + 5)
        return await c.get_entity(handle), ""
    except (ValueError, TypeError) as e:
        return None, f"адрес не найден ({type(e).__name__})"
    except RPCError as e:
        kind = classify(e)
        if kind:
            raise stop_all(p, acc.number, kind, type(e).__name__)
        return None, f"адрес недоступен ({type(e).__name__})"


async def _last_incoming_id(c, ent, after_id: int) -> int:
    msgs = await c.get_messages(ent, min_id=after_id, limit=30)
    inc = [m.id for m in msgs if not m.out]
    return max(inc) if inc else 0


async def send(p: Profile, acc: Account, queue: Path, send: bool = False, now_fn=None) -> int:
    """Код выхода: 0 — прошло, 1 — сбой записи или неизвестный отказ, 2 — отказ до начала, 4 — стоп аккаунта."""
    from telethon.errors import RPCError
    from telethon.tl.types import User

    from lead_catcher.collect import _connected

    o = cfg(p)
    if acc.number != o.account:
        raise ProfileError(f"контакт закреплён за номером {o.account} (contact.account), а не {acc.number}")
    d = contact_dir(p)
    now_fn = now_fn or (lambda: dt.datetime.now(dt.timezone.utc))
    if stop_flag(d).exists():
        print(f"ОТКАЗ: включён стоп-кран ({stop_flag(d).read_text(encoding='utf-8').strip()}). "
              "Снять — contact-resume (решение человека).")
        return 2
    st = fresh_stop(p, acc.number)
    if st:
        print(f"ОТКАЗ: у номера {acc.number} стоп {st.get('time')}: {st.get('kind')} — отправку не начинаю.")
        return 2
    allow = allowlist(d)
    rows = read_queue(queue, (SEND_STATUS,) if send else (SEND_STATUS, DRAFT_STATUS))
    jr = journal(d)
    stop_list = blocked(d)
    mode = "ОТПРАВКА" if send else "сухой прогон (ничего не отправляется; отправить — флаг --send)"
    print(f"{mode}; номер {acc.number}; строк к разбору: {len(rows)}; в белом списке: {len(allow)}; "
          f"новых адресатов в сутки не больше {o.per_day}; окно {o.window[0]}:00–{o.window[1]}:00; "
          f"пауза {o.interval_s[0] // 60}–{o.interval_s[1] // 60} мин")
    if send and not in_window(o, now_fn()):
        print(f"ОТКАЗ: сейчас {local_now(o, now_fn()):%H:%M} — вне окна отправки")
        return 2
    left = o.per_day - new_today(jr, acc.number, o, now_fn())
    jf = d / "журнал-отправок.jsonl"
    before = len(_jsonl(jf))
    written = sent_n = new_n = 0
    this_run: set[str] = set()
    c = await _connected(acc)
    try:
        for i, r in enumerate(rows, 1):
            h = norm(r.get("адресат", ""))
            tpl = r.get("шаблон", "")

            def log(outcome: str, text: str = "", **extra):
                nonlocal written
                rec = {"время": now_fn().isoformat(timespec="seconds"),
                       "время_местное": local_now(o, now_fn()).isoformat(timespec="seconds"),
                       "аккаунт": acc.number, "адрес": h, "шаблон": tpl, "исход": outcome,
                       "текст_хэш": hashlib.sha1(text.encode()).hexdigest()[:12] if text else "", **extra}
                if send:
                    _append(jf, rec)
                    written += 1
                print(f"  {i}. {_short(h)} [{tpl}]: {outcome}")

            if any(x.get("адрес") == h and x.get("шаблон") == tpl for x in sent_rows(jr, h)):
                print(f"  {i}. {_short(h)} [{tpl}]: уже отправлено раньше — пропуск без записи")
                continue
            if h not in allow:
                log("пропуск: адресата нет в белом списке")
                continue
            kind = allow[h]["тип"]
            if h in stop_list:
                log("пропуск: в списке «не писать»")
                continue
            if h in this_run:
                log("пропуск: этому адресату в этом прогоне уже писали — следующее сообщение в следующем прогоне")
                continue
            body, why, approved = load_template(p, tpl)
            if body is None or (send and not approved):
                log(f"пропуск: {why}")
                continue
            try:
                fields = parse_fields(r.get("поля", ""))
            except ValueError as e:
                log(f"пропуск: {e}")
                continue
            text, why = render(body, fields) if body != START else (START, "")
            if text is None:
                log(f"пропуск: {why}")
                continue
            prob = text_problem(o, kind, text)
            if prob:
                log(f"пропуск: {prob}", text)
                continue
            prev = sent_rows(jr, h)
            is_new = not prev
            if kind == "админ" and is_new and len(text) > o.first_max_chars:
                log(f"пропуск: первое касание длиннее {o.first_max_chars} знаков ({len(text)}) — сначала короткий "
                    "вопрос, подробности после ответа", text)
                continue
            if kind == "админ" and len(prev) >= o.max_touches:
                log(f"пропуск: уже {len(prev)} касания — больше {o.max_touches} нельзя", text)
                continue
            if kind == "бот" and len(prev) >= o.bot_max_messages:
                log(f"пропуск: в диалоге с ботом уже {len(prev)} сообщений (предел {o.bot_max_messages})", text)
                continue
            if kind == "админ" and prev:
                last_t = dt.datetime.fromisoformat(prev[-1]["время"])
                if now_fn() - last_t < dt.timedelta(days=o.repeat_after_days):
                    log(f"пропуск: повтор раньше {o.repeat_after_days} дн. после прошлого касания", text)
                    continue
            if is_new and send and new_n >= left:
                print(f"  лимит {o.per_day} новых адресатов в сутки выбран — остальное завтра")
                break
            ent, why = await _entity(c, p, acc, h)
            if ent is None:
                log(f"пропуск: {why}", text)
                continue
            if not isinstance(ent, User):
                log("пропуск: адрес — группа или канал, не человек и не бот", text)
                continue
            if ent.is_self or ent.deleted:
                log("пропуск: это мы сами или удалённый аккаунт", text)
                continue
            if kind == "бот" and not ent.bot:
                log("пропуск: в списке «бот», а в Telegram это человек", text)
                continue
            if kind == "админ" and ent.bot:
                log("пропуск: в списке «админ», а в Telegram это бот", text)
                continue
            if prev:
                answered = await _last_incoming_id(c, ent, int(prev[-1].get("наше") or 0))
                if kind == "бот" and not answered:
                    log("пропуск: бот ещё не ответил на прошлое сообщение", text)
                    continue
                if kind == "админ" and answered:
                    log("пропуск: администратор ответил — дальше переписку ведёт человек", text)
                    continue
            if not send:
                waits = [w for w, cond in (("утверждения шаблона", not approved),
                                           ("статуса «отправить»", r.get("статус", "").lower() != SEND_STATUS)) if cond]
                log("отправил бы" + (f" после {' и '.join(waits)}" if waits else ""), text)
                print("     текст: " + text.replace("\n", " ")[:900])
                this_run.add(h)
                continue
            try:
                out = await c.send_message(ent, text)
                back = await c.get_messages(ent, ids=out.id)
                ok = back is not None and (back.message or "").strip() == text.strip()
                log("отправлено" if ok else "отправлено, но не прочитано обратно", text,
                    user_id=ent.id, тип=kind, наше=out.id)
                if ok:
                    sent_n += 1
                    new_n += 1 if is_new else 0
                    this_run.add(h)
                    jr.append({"адрес": h, "шаблон": tpl, "исход": "отправлено",
                               "время": now_fn().isoformat(timespec="seconds"),
                               "наше": out.id, "аккаунт": acc.number,
                               "время_местное": local_now(o, now_fn()).isoformat(timespec="seconds")})
            except RPCError as e:
                kind_stop = classify(e)
                if kind_stop:
                    raise stop_all(p, acc.number, kind_stop, type(e).__name__)
                name = type(e).__name__
                if any(x in name or x in str(e) for x in NOT_DELIVERED):
                    log(f"не доставлено: {name}", text)
                    continue
                log(f"СТОП прогона: неизвестный отказ Telegram {name}", text)
                print("  Отправка остановлена до разбора — неизвестный отказ может быть началом ограничения.")
                return 1
            if i < len(rows):
                w = random.uniform(*o.interval_s)
                print(f"     пауза {w / 60:.1f} мин")
                await asyncio.sleep(w)
                if not in_window(o, now_fn()) or stop_flag(d).exists():
                    print("  окно закончилось или включён стоп-кран — остальное позже")
                    break
    finally:
        await c.disconnect()
    if send:
        back_n = len(_jsonl(jf)) - before
        print(f"отправлено {sent_n}; строк журнала записано {written}, прочитано обратно {back_n}; журнал: {jf}")
        if rows and written == 0:
            print("ОШИБКА: очередь не пуста, а в журнал не записано ни строки")
            return 1
        return 0 if back_n == written else 1
    return 0


# --- ответы ----------------------------------------------------------------------------------------------------

async def inbox(p: Profile, acc: Account) -> int:
    """Ответы адресатов: новые входящие после нашего первого сообщения — в ответы.jsonl (private), сводка на экран
    обезличенно. «Не пишите», «спам» — в стоп-лист. Сообщения прочитанными не отмечаются.

    С 1.8.1 читаются и диалоги, которые человек начал руками с этого номера: адресаты белого списка без записи в
    журнале ловца. Наши сообщения, отправленные не ловцом (руками), — в ручные-отправки.jsonl: их видно, а журнал
    отправок ловца они не меняют. Только чтение: ничего не отправляется и не отмечается прочитанным."""
    from telethon.errors import RPCError

    from lead_catcher.collect import _connected

    cfg(p)
    d = contact_dir(p)
    jr = [r for r in journal(d) if r.get("исход") == "отправлено" and r.get("аккаунт") == acc.number]
    first: dict[str, dict] = {}
    for r in jr:
        first.setdefault(r["адрес"], r)
    ours = {(r["адрес"], int(r.get("наше") or 0)) for r in jr}
    ours |= {(r.get("адрес"), int(r.get("наше") or 0)) for r in _jsonl(d / "журнал-ответов.jsonl")  # contact-reply
             if r.get("наше")}
    targets: list[tuple[str, dict | None]] = list(first.items())
    targets += [(h, None) for h in allowlist(d) if h not in first]
    af = d / "ответы.jsonl"
    mf = d / "ручные-отправки.jsonl"
    seen = {(r["адрес"], r["id"]) for r in _jsonl(af)}
    seen_out = {(r["адрес"], r["id"]) for r in _jsonl(mf)}
    stop_list = blocked(d)
    new = manual_new = 0
    c = await _connected(acc)
    try:
        for h, r in targets:
            try:
                ent = await c.get_entity(h)
                min_id = int(r.get("наше") or 0) - 1 if r else 0
                msgs = sorted(await c.get_messages(ent, min_id=min_id, limit=50), key=lambda m: m.id)
            except RPCError as e:
                kind = classify(e)
                if kind:
                    raise stop_all(p, acc.number, kind, type(e).__name__)
                print(f"  {_short(h)}: не прочитать ({type(e).__name__})")
                continue
            except ValueError:
                print(f"  {_short(h)}: адрес не найден")
                continue
            if r is None:
                outs = [m for m in msgs if m.out]
                if not outs:
                    print(f"  {_short(h)}: диалога с этого номера нет")
                    continue
                msgs = [m for m in msgs if m.id >= outs[0].id]
            for m in msgs:
                if m.out and (h, m.id) not in ours and (h, m.id) not in seen_out:
                    _append(mf, {"адрес": h, "id": m.id, "дата": m.date.isoformat(timespec="seconds"),
                                 "текст": m.message or "[не текст]"})
                    seen_out.add((h, m.id))
                    manual_new += 1
            for m in msgs:
                if m.out and (h, m.id) not in ours:
                    print(f"  {_short(h)}: наше вручную {m.date:%d.%m %H:%M}: {clean(m.message or '[не текст]')[:200]}")
            inc = [m for m in msgs if not m.out]
            if not inc:
                print(f"  {_short(h)}: ответа нет")
                continue
            for m in inc:
                if (h, m.id) in seen:
                    continue
                txt = m.message or "[не текст]"
                opt = bool(OPT_OUT_RX.search(txt))
                _append(af, {"адрес": h, "id": m.id, "дата": m.date.isoformat(timespec="seconds"),
                             "текст": txt, "просит_не_писать": opt})
                new += 1
                if opt and h not in stop_list:
                    add_blocked(d, h, "попросил не писать")
                    stop_list.add(h)
            last = inc[-1]
            flag = " — ПРОСИТ НЕ ПИСАТЬ, в стоп-листе" if h in stop_list else ""
            print(f"  {_short(h)}: ответов {len(inc)}, последний {last.date:%d.%m %H:%M}: "
                  f"{clean(last.message or '[не текст]')[:300]}{flag}")
    finally:
        await c.disconnect()
    back = len(_jsonl(af))
    print(f"новых ответов записано: {new}; всего в файле: {back}; файл: {af}")
    if manual_new or mf.is_file():
        print(f"наших сообщений вручную записано: {manual_new}; всего в файле: {len(_jsonl(mf))}; файл: {mf}")
    return 0
