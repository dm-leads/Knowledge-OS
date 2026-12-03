"""Ответы в начатых диалогах с администраторами и ботами — `contact-reply` (дополнение ADR-0010 от 02.12.2026).

Агент готовит ответ, человек утверждает, ловец отправляет. Защиты — в коде:
- ответ только тому, кто ответил: адресат из белого списка, не в стоп-листе, и в диалоге есть входящее сообщение
  позже нашего последнего исходящего (нашего — любого: ловца или ручного). Нет входящего — отказ: новым людям
  команда не пишет ни при каких условиях;
- одно наше сообщение на одно входящее: после отправки наше сообщение позже входящего, следующая строка тому же
  адресату — отказ, пока он не ответит снова;
- текст — либо строка очереди, утверждённая человеком (статус «отправить», «утвердил» не пусто, текст совпадает с
  хэшем строки до символа), либо утверждённый шаблон ответа (`<templates>/ответы/*.txt` с первой строкой
  «утверждено: ГГГГ-ММ-ДД, кто») — по нему строки уходят без поштучного «да», в тех же лимитах;
- длина до contact.reply.max_chars (900); ссылки — только если в строке «ссылки» = «да»;
- отправка — только при contact.reply.enabled: true и с флагом --send; без него — сухой прогон;
- свой стоп-кран `стоп-ответы.flag` (contact-reply-stop / contact-reply-resume); стоп-кран новых адресатов
  ответы не держит. Любой стоп-сигнал Telegram — PeerFlood, бан, и в ответах любое ожидание FloodWait — стоп
  прогона, запись в stops.jsonl и оба стоп-крана; свежий стоп номера (24 ч) — отправка не начинается;
- утверждение «по правилу агента» («утвердил» начинается с «агент», с 1.10.0): агент отвечает сам, без поштучного
  «да», но код пропускает только текст без слов обязательства (берём, оплата, счёт, договорились, согласны,
  бронируем, erid, маркировка…), без ссылок и сумм, до 300 знаков, заканчивающийся вопросом — или утверждённый
  шаблон фактов о компании (строка «агенту: да» в заголовке). Не прошёл — статус «нужен Дмитрий», не отправляется;
- уже отправленный в диалог текст (вручную или ловцом) повторно не уходит;
- с 1.14.0 (правило владельца 03.12.2026): по правилу агента ответ уходит, только если во входящих после нашего
  последнего сообщения есть суть — одно приветствие («добрый день», «привет», «да?») права на ответ не даёт, строка
  ждёт следующего сообщения (`greeting_only`);
- лимиты: ответов ловца в сутки и в час (ручные сообщения человека в лимит не входят, только в журнал и в правило
  «одно на одно»), случайная пауза между отправками, окно часов contact.window; суточная пауза после стопа номера (fresh_stop) с 1.10.1 держит только contact-send;
- после отправки сообщение читается обратно из диалога; журнал — журнал-ответов.jsonl (хэш текста, id сообщения,
  id входящего), журнал первых касаний не трогается; итог строки — в CSV очереди (статус, время, ошибка).
"""
from __future__ import annotations

import asyncio
import csv
import datetime as dt
import hashlib
import random
import re
from pathlib import Path

from lead_catcher.accounts import Account
from lead_catcher.contact import (LINK_RX, APPROVED_RX, _append, _jsonl, _short, allowlist, blocked, cfg, contact_dir,
                                  journal, local_now, in_window, norm, reply_flag, stop_all)
from lead_catcher.outreach import NOT_DELIVERED, fresh_stop
from lead_catcher.profile import Profile, ProfileError
from lead_catcher.stops import classify

SEND, DRAFT, SENT, REFUSED, OWNER = "отправить", "черновик", "отправлено", "отказ", "нужен Дмитрий"
COLUMNS = ["адресат", "шаблон", "текст", "хэш", "ссылки", "статус", "утвердил", "время", "ошибка"]
JOURNAL = "журнал-ответов.jsonl"
TEMPLATE_DIR = "ответы"

# Утверждение «по правилу агента» (решение владельца 02.12.2026): агент сам отвечает в начатых диалогах уточняющим
# вопросом или фактами о компании, без обязательств. Текст проверяет код; не прошёл — статус «нужен Дмитрий».
AGENT_PREFIX = "агент"
AGENT_MAX_CHARS = 300
COMMIT_RX = re.compile(
    r"бер[её]м|возьм[её]м|оплат|\bсч[её]т|договорил|соглас|брониру|забронир|куп(им|лю)|закаж|закаже|erid|маркир|"
    r"предоплат|переведу|переведём|переведем|подпиш|договор\b", re.I)
SUM_RX = re.compile(r"₽|\d[\d\s.,]*\s*(руб|р\.|р\b|тыс|к\b|k\b)|\bруб", re.I)


def is_agent(approver: str) -> bool:
    return (approver or "").strip().lower().startswith(AGENT_PREFIX)


def agent_problem(text: str, facts_template: bool) -> str | None:
    """Почему текст нельзя отправить по правилу агента (None — можно)."""
    t = (text or "").strip()
    m = COMMIT_RX.search(t)
    if m:
        return f"слово обязательства или решения «{m.group(0)}»"
    if LINK_RX.search(t):
        return "ссылка в тексте"
    if SUM_RX.search(t):
        return "сумма в тексте"
    if len(t) > AGENT_MAX_CHARS:
        return f"длиннее {AGENT_MAX_CHARS} знаков ({len(t)})"
    if not facts_template and not t.endswith("?"):
        return "не заканчивается вопросом и не шаблон фактов о компании"
    return None


# Правило владельца 03.12.2026: на одно приветствие («добрый день», «привет», «да?») агент не отвечает — ждёт сути
# (цена, условия, вопрос к нам, список чатов). Проверка — по всем входящим после нашего последнего сообщения.
GREETING_RX = re.compile(
    r"^(?:добр(?:ый|ое|ого)\s+(?:день|дня|вечер|вечера|утро|утра)|доброго\s+времени\s+суток|здравствуйте|здравствуй|"
    r"здрасте|привет(?:ствую)?|приветик|хай|hello|hi|салют|алло|да|слушаю|ок|окей|ok|угу|добрый)$", re.I)


def greeting_only(messages) -> bool:
    """True — во входящих после нашего последнего сообщения только приветствия или пусто: права на ответ нет.
    Медиа (фото, файл, голос) без текста — содержание: прайс часто приходит картинкой."""
    if not messages:
        return True
    for m in messages:
        if getattr(m, "media", None) is not None:
            return False
        txt = (getattr(m, "message", "") or "").lower()
        parts = [re.sub(r"[^\w\s]", " ", x).strip() for x in re.split(r"[.,!?;:\n]+", txt)]
        parts = [" ".join(x.split()) for x in parts if x.strip()]
        if any(not GREETING_RX.match(x) for x in parts):
            return False
    return True


def text_hash(text: str) -> str:
    """Хэш утверждённого текста: 12 знаков sha1 от текста без крайних пробелов."""
    return hashlib.sha1((text or "").strip().encode("utf-8")).hexdigest()[:12]


def set_reply_stop(p: Profile, why: str) -> str:
    f = reply_flag(contact_dir(p))
    f.write_text(f"{dt.datetime.now().isoformat(timespec='seconds')} {why}\n", encoding="utf-8")
    return f"стоп-кран ответов включён: {f}. Снять — contact-reply-resume (решение человека)."


def clear_reply_stop(p: Profile) -> str:
    f = reply_flag(contact_dir(p))
    if not f.exists():
        return "стоп-крана ответов нет"
    f.unlink()
    return "стоп-кран ответов снят"


AGENT_MARK_RX = re.compile(r"^агенту:\s*да\b", re.I)


def load_reply_template(p: Profile, name: str) -> tuple[str | None, str, bool, bool]:
    """(текст, причина отказа, утверждён ли, разрешён ли агенту) — шаблон ответа из <templates>/ответы/<имя>.txt.
    Заголовок: первая строка «утверждено: ГГГГ-ММ-ДД, кто»; строка «агенту: да» — шаблон фактов о компании, агент
    отправляет его без поштучного утверждения. Полей нет."""
    tdir = (cfg(p).templates / TEMPLATE_DIR).resolve()
    f = (tdir / f"{name.strip()}.txt").resolve()
    if tdir not in f.parents or not f.is_file():
        return None, f"нет шаблона ответа {name!r} в {tdir}", False, False
    raw = f.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    head, sep, body = raw.partition("\n---\n")
    if not sep:
        return None, f"шаблон ответа {name!r}: нет строки «---» после заголовка", False, False
    if "{" in body:
        return None, f"шаблон ответа {name!r}: подстановок нет — уберите {{…}}", False, False
    lines = head.strip().splitlines()
    ok = bool(APPROVED_RX.match(lines[0] if lines else ""))
    agent = ok and any(AGENT_MARK_RX.match(x.strip()) for x in lines[1:])
    return body.strip(), "" if ok else f"шаблон ответа {name!r} не утверждён", ok, agent


def read_rows(f: Path) -> list[dict]:
    if not f.is_file():
        raise ProfileError(f"нет очереди ответов {f}")
    with f.open(encoding="utf-8-sig", newline="") as fh:
        rows = [{(k or "").strip(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(fh, delimiter=";")]
    return rows


def write_rows(f: Path, rows: list[dict]) -> None:
    cols = COLUMNS + [k for r in rows for k in r if k not in COLUMNS]
    cols = list(dict.fromkeys(cols))
    with f.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter=";", lineterminator="\r\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def outgoing_counts(d: Path, account: int, o, now: dt.datetime) -> tuple[int, int]:
    """Ответов ловца за местные сутки и за последний час. Ручные сообщения человека в лимит не входят (решение
    владельца 02.12.2026) — только в журнал ручных отправок и в правило «одно наше на одно входящее»."""
    times = [r.get("время", "") for r in _jsonl(d / JOURNAL)
             if r.get("исход") == SENT and str(r.get("аккаунт")) == str(account)]
    day = local_now(o, now).date()
    n_day = n_hour = 0
    for t in times:
        try:
            x = dt.datetime.fromisoformat(t)
        except (TypeError, ValueError):
            continue
        if x.tzinfo is None:
            x = x.replace(tzinfo=dt.timezone.utc)
        if local_now(o, x).date() == day:
            n_day += 1
        if dt.timedelta(0) <= now - x < dt.timedelta(hours=1):
            n_hour += 1
    return n_day, n_hour


async def reply(p: Profile, acc: Account, queue: Path, send: bool = False, now_fn=None) -> int:
    """Код выхода: 0 — прошло, 1 — сбой записи или неизвестный отказ, 2 — отказ до начала, 4 — стоп аккаунта."""
    from telethon.errors import FloodWaitError, RPCError
    from telethon.tl.types import User

    from lead_catcher.collect import _connected
    from lead_catcher.contact import _entity

    o = cfg(p)
    r_cfg = o.reply
    if acc.number != o.account:
        raise ProfileError(f"контакт закреплён за номером {o.account} (contact.account), а не {acc.number}")
    if send and not r_cfg.enabled:
        print("ОТКАЗ: ответы выключены — в профиле нет contact.reply.enabled: true (решение человека). "
              "Сухой прогон — без --send.")
        return 2
    d = contact_dir(p)
    now_fn = now_fn or (lambda: dt.datetime.now(dt.timezone.utc))
    blocks = []
    if reply_flag(d).exists():
        blocks.append(f"включён стоп-кран ответов ({reply_flag(d).read_text(encoding='utf-8').strip()}); "
                      "снять — contact-reply-resume (решение человека)")
    st = fresh_stop(p, acc.number)
    if st:   # с 1.10.1 суточная пауза после стопа держит только новых адресатов (contact-send), не ответы
        print(f"справка: у номера {acc.number} стоп {st.get('time')}: {st.get('kind')} — новым адресатам пауза 24 ч; "
              "ответам тем, кто пишет сам, не мешает (решение владельца 02.12.2026). Стоп-сигнал на ответе — стоп всего.")
    if blocks and send:
        print("ОТКАЗ: " + "; ".join(blocks) + " — отправку не начинаю.")
        return 2
    for b in blocks:     # сухой прогон только читает: показать, что отправка сейчас была бы отказана
        print(f"ВНИМАНИЕ: {b} — отправка сейчас была бы отказана; сухой прогон продолжается.")
    rows = read_rows(queue)
    take = (SEND,) if send else (SEND, DRAFT)
    todo = [i for i, r in enumerate(rows) if r.get("статус", "").lower() in take]
    allow, stop_list = allowlist(d), blocked(d)
    known_out = {(x.get("адрес"), int(x.get("наше") or 0)) for x in journal(d) + _jsonl(d / JOURNAL)}
    known_out |= {(x.get("адрес"), int(x.get("id") or 0)) for x in _jsonl(d / "ручные-отправки.jsonl")}
    n_day, n_hour = outgoing_counts(d, acc.number, o, now_fn())
    mode = "ОТПРАВКА" if send else "сухой прогон (ничего не отправляется; отправить — флаг --send)"
    print(f"{mode}; номер {acc.number}; строк к разбору: {len(todo)}; наших сообщений сегодня {n_day} из "
          f"{r_cfg.per_day}, за час {n_hour} из {r_cfg.per_hour}; окно {o.window[0]}:00–{o.window[1]}:00; "
          f"пауза {r_cfg.interval_s[0] // 60}–{r_cfg.interval_s[1] // 60} мин")
    if send and not in_window(o, now_fn()):
        print(f"ОТКАЗ: сейчас {local_now(o, now_fn()):%H:%M} — вне окна отправки")
        return 2
    jf = d / JOURNAL
    before = len(_jsonl(jf))
    written = sent_n = 0
    this_run: set[str] = set()
    c = await _connected(acc)
    try:
        for k, i in enumerate(todo, 1):
            r = rows[i]
            h = norm(r.get("адресат", ""))
            tpl = r.get("шаблон", "")

            def done(status: str | None, why: str = "", text: str = "", **extra):
                """status None — строка остаётся как была (лимит, окно): повторить позже."""
                nonlocal written
                outcome = status if not why else f"{status or 'позже'}: {why}"
                print(f"  {k}. {_short(h)}{f' [{tpl}]' if tpl else ''}: {outcome}")
                if not send:
                    return
                if status:
                    r["статус"] = status
                r["ошибка"] = why
                if status == SENT:
                    r["время"] = local_now(o, now_fn()).strftime("%d.%m.%Y %H:%M")
                _append(jf, {"время": now_fn().isoformat(timespec="seconds"),
                             "время_местное": local_now(o, now_fn()).isoformat(timespec="seconds"),
                             "аккаунт": acc.number, "адрес": h, "шаблон": tpl, "исход": outcome,
                             "текст_хэш": text_hash(text) if text else "", **extra})
                written += 1

            if not h:
                done(REFUSED, "пустой адресат")
                continue
            if h not in allow:
                done(REFUSED, "адресата нет в белом списке")
                continue
            kind = allow[h]["тип"]
            if h in stop_list:
                done(REFUSED, "в списке «не писать»")
                continue
            if h in this_run:
                done(REFUSED, "этому адресату в этом прогоне уже ответили — одно сообщение на одно входящее")
                continue
            approver = r.get("утвердил", "").strip()
            facts = False
            if tpl:
                text, why, approved, facts = load_reply_template(p, tpl)
                if text is None or (send and not approved):
                    done(REFUSED, why)
                    continue
                if send and not facts and not approver:
                    done(OWNER, f"шаблон {tpl!r} не разрешён агенту («агенту: да») — нужен человек")
                    continue
            else:
                text, approved = r.get("текст", ""), True
                if text_hash(text) != r.get("хэш", "").strip().lower():
                    done(REFUSED, "текст не совпадает с утверждённым (хэш) — пересчитать хэш и утвердить заново")
                    continue
                if send and not approver:
                    done(REFUSED, "не указано, кто утвердил")
                    continue
            t = (text or "").strip()
            if not t:
                done(REFUSED, "пустой текст")
                continue
            if is_agent(approver) or (tpl and facts and not approver):
                prob = agent_problem(t, facts_template=bool(tpl and facts))
                if prob:
                    done(OWNER, f"по правилу агента нельзя: {prob}", t)
                    continue
            if len(t) > r_cfg.max_chars:
                done(REFUSED, f"длиннее {r_cfg.max_chars} знаков ({len(t)})", t)
                continue
            if LINK_RX.search(t) and r.get("ссылки", "").strip().lower() not in ("да", "yes", "1"):
                done(REFUSED, "ссылка в тексте, а в строке не разрешено («ссылки» = «да»)", t)
                continue
            if send and (n_day >= r_cfg.per_day or n_hour >= r_cfg.per_hour):
                lim = f"в сутки {r_cfg.per_day}" if n_day >= r_cfg.per_day else f"в час {r_cfg.per_hour}"
                print(f"  лимит наших сообщений {lim} выбран — остальное позже")
                done(None, f"лимит {lim}")
                break
            ent, why = await _entity(c, p, acc, h, strict=True)
            if ent is None:
                done(REFUSED, why, t)
                continue
            if not isinstance(ent, User) or ent.is_self or ent.deleted:
                done(REFUSED, "адрес — не человек и не бот (группа, канал, мы сами или удалённый)", t)
                continue
            if kind == "бот" and not ent.bot:
                done(REFUSED, "в списке «бот», а в Telegram это человек", t)
                continue
            if kind == "админ" and ent.bot:
                done(REFUSED, "в списке «админ», а в Telegram это бот", t)
                continue
            try:
                msgs = sorted(await c.get_messages(ent, limit=30), key=lambda m: m.id)
            except FloodWaitError as e:
                raise stop_all(p, acc.number, f"ожидание {e.seconds} с (ответы)", "FloodWaitError")
            except RPCError as e:
                ks = classify(e)
                if ks:
                    raise stop_all(p, acc.number, ks, type(e).__name__)
                done(REFUSED, f"диалог не прочитать ({type(e).__name__})", t)
                continue
            for m in msgs:          # ручные сообщения человека — тоже касания, в общий учёт
                if m.out and (h, m.id) not in known_out:
                    _append(d / "ручные-отправки.jsonl", {"адрес": h, "id": m.id,
                                                          "дата": m.date.isoformat(timespec="seconds"),
                                                          "текст": m.message or "[не текст]"})
                    known_out.add((h, m.id))
            last_in = max((m.id for m in msgs if not m.out), default=0)
            last_out = max((m.id for m in msgs if m.out), default=0)
            if not last_in:
                done(REFUSED, "в диалоге нет входящих — новым людям не пишем", t)
                continue
            if last_out > last_in:
                done(REFUSED, "на последнее входящее уже ответили — ждём нового сообщения", t)
                continue
            if is_agent(approver) or (tpl and facts and not approver):
                fresh = [m for m in msgs if not m.out and m.id > last_out]
                if greeting_only(fresh):
                    done(None, "входящее без сути (только приветствие) — ждём следующего сообщения (правило 03.12)", t)
                    continue
            if any(m.out and (m.message or "").strip() == t for m in msgs):
                done(REFUSED, "этот текст уже отправлен в диалог (вручную или ловцом) — повтор не нужен", t)
                continue
            if not send:
                waits = [w for w, cond in (("утверждения шаблона", not approved),
                                           ("статуса «отправить»", r.get("статус", "").lower() != SEND),
                                           ("«утвердил»", not tpl and not r.get("утвердил", "").strip())) if cond]
                done("отправил бы" + (f" после {', '.join(waits)}" if waits else ""), "", t)
                print("     текст: " + t.replace("\n", " ")[:900])
                this_run.add(h)
                continue
            try:
                out = await c.send_message(ent, t)
                back = await c.get_messages(ent, ids=out.id)
            except FloodWaitError as e:
                raise stop_all(p, acc.number, f"ожидание {e.seconds} с (ответы)", "FloodWaitError")
            except RPCError as e:
                ks = classify(e)
                if ks:
                    raise stop_all(p, acc.number, ks, type(e).__name__)
                name = type(e).__name__
                if any(x in name or x in str(e) for x in NOT_DELIVERED):
                    done(REFUSED, f"не доставлено: {name}", t)
                    continue
                done(None, f"неизвестный отказ Telegram {name} — прогон остановлен до разбора", t)
                return 1
            ok = back is not None and (back.message or "").strip() == t
            if ok:
                done(SENT, "", t, наше=out.id, ответ_на=last_in, user_id=ent.id, тип=kind)
                sent_n += 1
                n_day += 1
                n_hour += 1
                this_run.add(h)
                known_out.add((h, out.id))
            else:
                done(None, "отправлено, но не прочитано обратно — проверить диалог руками", t, наше=out.id)
            if k < len(todo):
                w = random.uniform(*r_cfg.interval_s)
                print(f"     пауза {w / 60:.1f} мин")
                await asyncio.sleep(w)
                if not in_window(o, now_fn()) or reply_flag(d).exists():
                    print("  окно закончилось или включён стоп-кран ответов — остальное позже")
                    break
    finally:
        await c.disconnect()
        if send:
            write_rows(queue, rows)
    if send:
        back_n = len(_jsonl(jf)) - before
        print(f"отправлено {sent_n}; строк журнала ответов записано {written}, прочитано обратно {back_n}; "
              f"журнал: {jf}; очередь обновлена: {queue}")
        if todo and written == 0:
            print("ОШИБКА: очередь не пуста, а в журнал не записано ни строки")
            return 1
        return 0 if back_n == written else 1
    return 0
