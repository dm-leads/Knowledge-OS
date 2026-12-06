"""Сбор, только чтение: карта чатов (этап 2), пробное чтение (этап 3), поиск по истории группы (этап 3, редкие
запросы за год). Без вступления в группы и без отправки чего-либо.

Тексты читаются и пишутся только по чатам из allowed_chats экземпляра (запрет в коде, не в промпте).
Исключение — карта чатов (find-chats): по найденным группам берёт последние 100 сообщений, чтобы посчитать живость;
сохраняет только даты, тексты и авторов не пишет и в память дальше функции не отдаёт (методология, этап 2).
Пишется только текст (обезличенный), дата, группа, ссылка; автор не запрашивается. Тексты для модели — под общим
дневным потолком (read-sample и search-groups вместе). Успех — записано = прочитано обратно и не ноль.
"""
from __future__ import annotations

import asyncio
import collections
import csv
import datetime as dt
import json
import random
import re
from pathlib import Path

from lead_catcher.accounts import Account, client
from lead_catcher.profile import Profile, ProfileError, norm_chat, split_window
from lead_catcher.redact import clean
from lead_catcher.stops import MAX_WAIT_S, StopSignal, classify, stop

TEXT_FILES = ("выборка-*.jsonl", "поиск-в-группах-*.jsonl", "ветки-*.jsonl")


def guard_allowed(p: Profile, chats: list[str]) -> list[str]:
    allowed = p.allowed()
    names = [norm_chat(c) for c in chats]
    bad = [c for c in names if c not in allowed]
    if bad:
        raise ProfileError(f"чатов нет в {p.allowed_chats.name}: {', '.join('@' + b for b in bad)} — "
                           "добавить их в список — решение человека")
    return names


async def pause(p: Profile, k: float = 1.0) -> None:
    base = max(p.seconds_between_requests, 1.0) * k
    await asyncio.sleep(random.uniform(base, base * 2))


def out_dir(p: Profile) -> Path:
    d = p.data_dir / dt.date.today().isoformat()
    d.mkdir(parents=True, exist_ok=True)
    return d


def new_file(d: Path, stem: str, ext: str) -> Path:
    """Новый файл, не затирая прежний (два запуска в одну секунду)."""
    base = f"{stem}-{dt.datetime.now():%H%M%S}"
    f, i = d / f"{base}{ext}", 1
    while f.exists():
        f, i = d / f"{base}-{i}{ext}", i + 1
    return f


def day_left(p: Profile, d: Path) -> int:
    used = sum(1 for pat in TEXT_FILES for f in d.glob(pat) for _ in f.open(encoding="utf-8"))
    return p.messages_per_day - used


async def handle(p: Profile, acc: Account, e: BaseException, strict: bool = False) -> None:
    """Стоп-сигнал — остановить прогон. FloodWait до 5 минут — выждать, затем продолжать (strict — любой FloodWait
    тоже стоп). Прочее — вызывающему."""
    from telethon.errors import FloodWaitError

    kind = classify(e)
    if not kind and strict and isinstance(e, FloodWaitError):
        kind = f"ожидание {e.seconds} с (строгий режим чтения)"
    if kind:
        raise stop(p, acc.number, kind, type(e).__name__)
    if isinstance(e, FloodWaitError) and e.seconds <= MAX_WAIT_S:
        print(f"  пауза по просьбе Телеграма: {e.seconds} с")
        await asyncio.sleep(e.seconds + 5)


TIMEOUT_EXIT = 5


class RunTimeout(SystemExit):
    """Прогон остановлен пределом времени (код выхода 5). Не стоп аккаунта: stops.jsonl не пишется, номер свободен."""
    def __init__(self):
        super().__init__(TIMEOUT_EXIT)


def over_deadline(p: Profile, started: dt.datetime) -> bool:
    """С 1.16.0: прогон дольше pace.run_timeout_min — стоп, а не молчаливое ожидание (06.12.2026 поиск висел 4+ ч)."""
    return dt.datetime.now(dt.timezone.utc) - started > dt.timedelta(minutes=p.run_timeout_min)


def timeout_record(p: Profile, acc: Account, cmd: str, why: str) -> None:
    """Предел времени сработал: причина — на экран и в data/timeouts.jsonl; прогон останавливается."""
    p.data_dir.mkdir(parents=True, exist_ok=True)
    with (p.data_dir / "timeouts.jsonl").open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"time": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                             "account": acc.number, "команда": cmd, "причина": why}, ensure_ascii=False) + "\n")
    print(f"СТОП по времени ({cmd}): {why}. Причина записана в data/timeouts.jsonl; прогон остановлен.")


async def _connected(acc: Account):
    """Подключение под замком сессии; замок снимается вместе с disconnect()."""
    from lead_catcher.lock import SessionLock

    lock = SessionLock(acc.session_file, acc.owner).acquire()
    c = client(acc)
    inner = c.disconnect

    async def disconnect():
        try:
            await inner()
        finally:
            lock.release()

    c.disconnect = disconnect
    await c.connect()
    if not await c.is_user_authorized():
        await c.disconnect()
        raise ProfileError(f"номер {acc.number}: нет входа — сначала `login {acc.number}`")
    return c


def _verify(out: Path, written: int, allow_zero: bool = False) -> int:
    back = sum(1 for _ in out.open(encoding="utf-8"))
    print(f"записано {written}, прочитано обратно {back}; файл: {out}")
    if back != written or (written == 0 and not allow_zero):
        return 1
    return 0


async def read_sample(p: Profile, acc: Account, groups: list[str], hours: int = 24, max_per_group: int = 300,
                      strict: bool = False) -> int:
    """Пробное чтение разрешённых чатов. С 1.11.0 рядом с выборкой — сводка по группам (только числа): прочитано за
    окно, служебных, сообщений от людей, уникальных авторов. Идентификаторы авторов в память дальше подсчёта не идут и
    нигде не пишутся. strict — любой FloodWait останавливает прогон."""
    pairs = [split_window(g) for g in groups]
    names = guard_allowed(p, [g for g, _ in pairs])
    windows = {n: (w or hours) for n, (_, w) in zip(names, pairs)}
    d = out_dir(p)
    left = day_left(p, d)
    if left <= 0:
        print(f"дневной потолок {p.messages_per_day} выбран — следующая порция завтра")
        return 0
    out = new_file(d, f"выборка-{hours}ч", ".jsonl")
    now = dt.datetime.now(dt.timezone.utc)
    written, seen, capped = 0, set(), False
    summary: list[list] = []
    c = await _connected(acc)
    try:
        with out.open("w", encoding="utf-8") as f:
            for g in names:
                if capped:
                    break
                since = now - dt.timedelta(hours=windows[g])
                n_read = n_kept = n_service = 0
                authors: set = set()
                try:
                    async for m in c.iter_messages(g, limit=max_per_group, wait_time=p.seconds_between_requests / 2):
                        if m.date < since:
                            break
                        n_read += 1
                        if getattr(m, "action", None) is not None:
                            n_service += 1
                            continue
                        authors.add(getattr(m, "sender_id", None))
                        text = clean(m.message or "")
                        if not text or text in seen:
                            continue
                        if written + n_kept >= left:
                            print(f"дневной потолок: осталось {left}, дальше не читаю")
                            capped = True
                            break
                        seen.add(text)
                        f.write(json.dumps({"id": f"{g}/{m.id}", "state": text[:1500], "группа": "@" + g,
                                            "окно_ч": windows[g], "дата": m.date.strftime("%d.%m.%Y %H:%M"),
                                            "ссылка": f"https://t.me/{g}/{m.id}"}, ensure_ascii=False) + "\n")
                        n_kept += 1
                except StopSignal:
                    raise
                except Exception as e:
                    await handle(p, acc, e, strict=strict)
                    print(f"@{g}: прервано — {type(e).__name__}")
                print(f"@{g}: прочитано за {windows[g]} ч {n_read}, в выборку {n_kept}")
                summary.append(["@" + g, windows[g], n_read, n_service, n_read - n_service, len(authors - {None}),
                                "да" if n_read >= max_per_group else "", "да" if capped else ""])
                authors.clear()
                written += n_kept
                await pause(p, 2)
    finally:
        await c.disconnect()
        if summary:
            sf = out.with_name(out.stem.replace("выборка", "сводка-выборки") + ".csv")
            with sf.open("w", encoding="utf-8-sig", newline="") as fh:
                w = csv.writer(fh, delimiter=";")
                w.writerow(["группа", "окно_ч", "прочитано", "служебных", "от_людей", "уникальных_авторов",
                            "упёрлись_в_max_per_group", "дневной_потолок"])
                w.writerows(summary)
            print(f"сводка по группам (только числа): {sf}")
    return _verify(out, written)


async def search_groups(p: Profile, acc: Account, groups: list[str], words: list[str], days: int = 365,
                        limit: int = 30, strict: bool = False, day_cap: int | None = None) -> int:
    """Поиск слов по истории разрешённых чатов. С 1.11.1: «совпадений» по группе и слову — до удаления повторов
    (сетевой пост в каждой группе считается в каждой), в выборку текст идёт один раз; strict — любой FloodWait стоп;
    day_cap — дневной потолок ниже профильного (только понизить)."""
    names = guard_allowed(p, groups)
    d = out_dir(p)
    left = day_left(p, d)
    if day_cap is not None:
        left = min(left, day_cap - (p.messages_per_day - left))
    if left <= 0:
        print(f"дневной потолок {p.messages_per_day} выбран — следующая порция завтра")
        return 0
    since = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)
    out = new_file(d, "поиск-в-группах", ".jsonl")
    written, seen, table, capped = 0, set(), collections.Counter(), False
    raw = collections.Counter()
    started = dt.datetime.now(dt.timezone.utc)
    c = await _connected(acc)

    async def fetch(g, w):
        got = []
        async for m in c.iter_messages(g, search=w, limit=limit, wait_time=p.seconds_between_requests / 2):
            if m.date < since:
                break
            got.append(m)
        return got

    try:
        with out.open("w", encoding="utf-8") as f:
            for g in names:
                for w in words:
                    if capped:
                        break
                    if over_deadline(p, started):
                        timeout_record(p, acc, "search-groups", f"прогон дольше {p.run_timeout_min} мин")
                        capped = True
                        break
                    n = 0
                    try:
                        try:
                            msgs = await asyncio.wait_for(fetch(g, w), timeout=p.request_timeout_s)
                        except asyncio.TimeoutError:
                            timeout_record(p, acc, "search-groups",
                                           f"@{g} «{w}»: запрос дольше {p.request_timeout_s} с")
                            capped = True
                            break
                        for m in msgs:
                            raw[(g, w)] += 1
                            text = clean(m.message or "")
                            if not text or text in seen:
                                continue
                            if written + n >= left:
                                print(f"дневной потолок: осталось {left}, дальше не ищу")
                                capped = True
                                break
                            seen.add(text)
                            f.write(json.dumps({"id": f"{g}/{m.id}", "state": text[:1500], "группа": "@" + g,
                                                "слово": w, "дата": m.date.strftime("%d.%m.%Y"),
                                                "ссылка": f"https://t.me/{g}/{m.id}"}, ensure_ascii=False) + "\n")
                            n += 1
                    except StopSignal:
                        raise
                    except Exception as e:
                        await handle(p, acc, e, strict=strict)
                        print(f"@{g} «{w}»: прервано — {type(e).__name__}")
                    table[(g, w)] = n
                    written += n
                    await pause(p, 1.5)
                if capped:
                    break
                await pause(p, 2)
    finally:
        await c.disconnect()
        if table:
            sf = out.with_name(out.stem.replace("поиск-в-группах", "сводка-поиска") + ".csv")
            with sf.open("w", encoding="utf-8-sig", newline="") as fh:
                wr = csv.writer(fh, delimiter=";")
                wr.writerow(["группа", "слово", "дней", "совпадений", "упёрлись_в_limit", "новых_текстов_в_выборку"])
                for (g, w), n in table.items():
                    wr.writerow(["@" + g, w, days, raw[(g, w)], "да" if raw[(g, w)] >= limit else "", n])
            print(f"сводка поиска (совпадения до удаления повторов): {sf}")
    for (g, w), n in table.items():
        print(f"  @{g} «{w}»: совпадений {raw[(g, w)]}, новых текстов {n}")
    return _verify(out, written, allow_zero=True)


LINK_RE = re.compile(r"t\.me/(?:c/)?([\w\d_]+)/(\d+)")


def thread_view(qid: int, q_sender, msgs: list, parents: list | None = None) -> list[dict]:
    """Ветка вокруг вопроса из окна сообщений: сам вопрос, всё, что написал его автор после, и цепочка ответов
    (ответ на вопрос, на автора или на ответ в цепочке). Роли — «автор» / «сосед»; кто именно — не пишется: номер
    отправителя живёт только в памяти этой функции. Чужие разговоры в окне отбрасываются."""
    chain, out = {qid}, []
    for m in reversed(parents or []):  # с 1.12.1: на что ответил автор вопроса — от дальнего к ближнему
        text = clean(m.message or "")
        if text and getattr(m, "action", None) is None:
            mine = q_sender is not None and getattr(m, "sender_id", None) == q_sender
            out.append({"роль": "автор до вопроса" if mine else "до вопроса", "ответ_на_цепочку": False,
                        "дата": m.date.strftime("%d.%m.%Y %H:%M"), "текст": text[:800]})
    for m in sorted((m for m in msgs if m is not None), key=lambda m: m.id):
        if getattr(m, "action", None) is not None or m.id < qid:
            continue
        rt = getattr(getattr(m, "reply_to", None), "reply_to_msg_id", None)
        mine = q_sender is not None and getattr(m, "sender_id", None) == q_sender
        if m.id == qid or mine or rt in chain:
            chain.add(m.id)
            text = clean(m.message or "")
            if text:
                out.append({"роль": "вопрос" if m.id == qid else ("автор" if mine else "сосед"),
                            "ответ_на_цепочку": rt in chain if m.id != qid else False,
                            "дата": m.date.strftime("%d.%m.%Y %H:%M"), "текст": text[:800]})
    return out


async def threads(p: Profile, acc: Account, links: list[str], after: int = 99, strict: bool = False) -> int:
    """Ветка переписки вокруг найденных вопросов (с 1.12.0): по ссылке t.me/<чат>/<номер> — один запрос окна
    сообщений [номер … номер+after]; в выборку — вопрос, дальнейшие сообщения его автора и цепочка ответов (роли без
    имён). Только разрешённые чаты, обезличивание, дневной потолок (одна ветка — одна строка), стоп-сигналы — как у
    поиска. Нужна, чтобы модель видела, чем закончилось обсуждение: купил, выбрал мастера, вопрос открыт."""
    pairs = []
    for s in links:
        m = LINK_RE.search(s)
        if not m:
            raise ProfileError(f"не ссылка на сообщение: {s!r}")
        pairs.append((norm_chat(m.group(1)), int(m.group(2))))
    guard_allowed(p, sorted({g for g, _ in pairs}))
    after = max(1, min(after, 190))
    d = out_dir(p)
    left = day_left(p, d)
    if left <= 0:
        print(f"дневной потолок {p.messages_per_day} выбран — следующая порция завтра")
        return 0
    out = new_file(d, "ветки", ".jsonl")
    written = 0
    c = await _connected(acc)
    try:
        with out.open("w", encoding="utf-8") as f:
            for g, mid in pairs:
                if written >= left:
                    print(f"дневной потолок: осталось {left}, дальше не читаю")
                    break
                try:
                    msgs = await c.get_messages(g, ids=list(range(mid, mid + after + 1)))
                except StopSignal:
                    raise
                except Exception as e:
                    await handle(p, acc, e, strict=strict)
                    print(f"@{g}/{mid}: прервано — {type(e).__name__}")
                    await pause(p, 1.5)
                    continue
                q = next((m for m in msgs if m is not None and m.id == mid), None)
                if q is None:
                    print(f"@{g}/{mid}: вопрос удалён или недоступен")
                    await pause(p, 1.5)
                    continue
                parents, cur = [], q
                for _ in range(3):  # сообщение, на которое ответил автор, и выше — до трёх шагов
                    pid = getattr(getattr(cur, "reply_to", None), "reply_to_msg_id", None)
                    if not pid or pid >= mid:
                        break
                    try:
                        cur = await c.get_messages(g, ids=pid)
                    except StopSignal:
                        raise
                    except Exception as e:
                        await handle(p, acc, e, strict=strict)
                        break
                    if cur is None:
                        break
                    parents.append(cur)
                    await pause(p, 1)
                view = thread_view(mid, getattr(q, "sender_id", None), msgs, parents)
                lines = [f"[{x['роль']} {x['дата']}] {x['текст']}" for x in view]
                f.write(json.dumps({"id": f"{g}/{mid}", "state": "\n".join(lines)[:4000], "группа": "@" + g,
                                    "дата": q.date.strftime("%d.%m.%Y"), "сообщений_в_ветке": len(view),
                                    "ответов_автора": sum(x["роль"] == "автор" for x in view),
                                    "ответов_соседей": sum(x["роль"] == "сосед" for x in view),
                                    "до_вопроса": sum(x["роль"].endswith("до вопроса") for x in view),
                                    "ссылка": f"https://t.me/{g}/{mid}"}, ensure_ascii=False) + "\n")
                written += 1
                await pause(p, 1.5)
    finally:
        await c.disconnect()
    return _verify(out, written, allow_zero=True)


def liveness(messages, now: dt.datetime) -> tuple[int, str, int]:
    """Живость по последним сообщениям группы: (сообщений за 7 дней, дата последнего, уникальных авторов за 7 дней).

    С 1.13.0. Автор — отправитель обычного сообщения (служебные «вступил/вышел» не считаются; сообщение без
    отправителя — анонимный админ — тоже). Идентификаторы живут только внутри функции: наружу — одно число,
    тексты не читаются."""
    dates = [m.date for m in messages if getattr(m, "date", None)]
    week = [m for m in messages if getattr(m, "date", None) and (now - m.date).days < 7]
    senders = set()
    for m in week:
        if getattr(m, "action", None) is not None:   # MessageService
            continue
        fid = getattr(m, "from_id", None)
        if fid is None:
            continue
        senders.add((type(fid).__name__, getattr(fid, "user_id", None) or getattr(fid, "channel_id", None)
                     or getattr(fid, "chat_id", None)))
    n_auth = len(senders)
    senders.clear()
    return len(week), (max(dates).strftime("%d.%m.%Y") if dates else ""), n_auth


AD_POST_RX = re.compile(r"\berid\b|#реклама|\bреклама\b", re.I)


def channel_stats(messages, now: dt.datetime, last_n: int = 20) -> dict:
    """Числа канала по последним постам (с 1.14.0): постов за 7 дней, средние и медианные просмотры последних
    last_n постов старше суток (свежие ещё набирают просмотры), рекламных постов среди прочитанных (пометка «реклама»
    или erid). Текст поста проверяется в памяти и не сохраняется; наружу — только числа."""
    posts = [m for m in messages if getattr(m, "date", None) and getattr(m, "action", None) is None]
    week = sum(1 for m in posts if (now - m.date).days < 7)
    aged = sorted((m for m in posts if now - m.date >= dt.timedelta(days=1) and getattr(m, "views", None) is not None),
                  key=lambda m: m.date, reverse=True)[:last_n]
    views = sorted(m.views for m in aged)
    ads = sum(1 for m in posts if AD_POST_RX.search(getattr(m, "message", "") or ""))
    return {"постов за 7 дней": week,
            "просмотров в среднем": round(sum(views) / len(views)) if views else "",
            "просмотров медиана": views[len(views) // 2] if views else "",
            "постов в расчёте просмотров": len(views),
            "рекламных постов": ads, "постов прочитано": len(posts),
            "последний пост": max(m.date for m in posts).strftime("%d.%m.%Y") if posts else ""}


async def find_chats(p: Profile, acc: Account, words: list[str], strict: bool = False,
                     channels: bool = False) -> int:
    """Карта открытых групп по словам или по списку @адресов: название, адрес, число участников и живость (даты
    последних 100 сообщений, с 1.13.0 — и число уникальных авторов за 7 дней). Тексты, имена, ники и id не
    сохраняются. В allowed_chats не пишет — решение человека."""
    from telethon import functions, types

    handles = [w for w in words if w.startswith("@")]
    if len(handles) > p.resolve_max_per_run:
        print(f"ОТКАЗ: @адресов {len(handles)} — за прогон не больше {p.resolve_max_per_run} (pace.resolve_max_per_run). "
              "Разбейте список на части с паузой между ними: поиск по адресу Telegram ограничивает (02.12.2026: "
              "ожидание 6657 с после 121 адреса подряд).")
        return 2
    runs_f = p.data_dir / "resolve-runs.jsonl"
    if handles and runs_f.is_file():
        last = [json.loads(x) for x in runs_f.read_text(encoding="utf-8").splitlines() if x.strip()]
        last = [r for r in last if r.get("account") == acc.number]
        if last:
            today = dt.datetime.now().astimezone().date()   # местные сутки устройства
            used = sum(int(r.get("handles") or 0) for r in last
                       if dt.datetime.fromisoformat(r["time"]).astimezone().date() == today)
            if used + len(handles) > p.resolve_max_per_day:
                print(f"ОТКАЗ: на номере {acc.number} сегодня уже {used} @адресов, с этим прогоном было бы "
                      f"{used + len(handles)} — за сутки не больше {p.resolve_max_per_day} (pace.resolve_max_per_day). "
                      f"Сегодня можно ещё {max(p.resolve_max_per_day - used, 0)}; остальное — завтра (03.12.2026: "
                      "ожидание 72859 с на 186-м адресе дня).")
                return 2
            ago = dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(last[-1]["time"])
            if ago < dt.timedelta(minutes=p.resolve_min_gap_min):
                left = p.resolve_min_gap_min - int(ago.total_seconds() // 60)
                print(f"ОТКАЗ: прошлый прогон по @адресам на номере {acc.number} был {int(ago.total_seconds() // 60)} мин "
                      f"назад — пауза {p.resolve_min_gap_min} мин (pace.resolve_min_gap_min), ещё ~{left} мин.")
                return 2
    found: dict[int, dict] = {}
    c = await _connected(acc)

    def _mark_run():   # пауза считается от конца прогона по @адресам (и после стопа)
        if handles:
            p.data_dir.mkdir(parents=True, exist_ok=True)
            with runs_f.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps({"time": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                                     "account": acc.number, "handles": len(handles)}) + "\n")

    started = dt.datetime.now(dt.timezone.utc)

    async def timed(req):
        """С 1.16.0: предел на запрос (pace.request_timeout_s) и на весь прогон (pace.run_timeout_min)."""
        if over_deadline(p, started):
            timeout_record(p, acc, "find-chats", f"прогон дольше {p.run_timeout_min} мин")
            raise RunTimeout()
        try:
            return await asyncio.wait_for(c(req), timeout=p.request_timeout_s)
        except asyncio.TimeoutError:
            timeout_record(p, acc, "find-chats", f"{type(req).__name__}: запрос дольше {p.request_timeout_s} с")
            raise RunTimeout() from None

    async def call(req):
        for _ in range(2):
            try:
                return await timed(req)
            except Exception as e:
                await handle(p, acc, e, strict=strict)  # стоп поднимет; короткое ожидание выждет — тогда повтор
                from telethon.errors import FloodWaitError
                if not isinstance(e, FloodWaitError):
                    raise
        return await timed(req)

    try:
        for h in [w for w in words if w.startswith("@")]:
            try:
                res = await call(functions.contacts.ResolveUsernameRequest(username=h.lstrip("@")))
                ch = res.chats[0] if res.chats else None
            except StopSignal:
                raise
            except Exception as e:
                print(f"{h}: не найдено — {type(e).__name__}")
                await pause(p)
                continue
            if isinstance(ch, types.Channel) and (ch.broadcast if channels else ch.megagroup):
                found.setdefault(ch.id, {"группа": ch.title, "адрес": h, "участников": ch.participants_count or "",
                                         "найдена по": {"списку"}, "_e": ch})
            elif channels:
                print(f"{h}: не канал (группа или закрытый) — пропускаю")
            else:
                print(f"{h}: не открытая группа (канал или закрытый чат) — пропускаю")
            await pause(p)
        for w in [w for w in words if not w.startswith("@")]:
            res = await call(functions.contacts.SearchRequest(q=w, limit=30))
            n = 0
            for ch in res.chats:
                if not isinstance(ch, types.Channel) or not (ch.broadcast if channels else ch.megagroup) \
                        or not ch.username:
                    continue
                n += 1
                row = found.setdefault(ch.id, {"группа": ch.title, "адрес": "@" + ch.username,
                                               "участников": ch.participants_count or "", "найдена по": set(),
                                               "_e": ch})
                row["найдена по"].add(w)
            print(f"«{w}»: открытых групп {n}")
            await pause(p, 1.5)
        now = dt.datetime.now(dt.timezone.utc)
        for row in found.values():
            if not row.get("участников"):   # при поиске по адресу Telegram часто не отдаёт число — карточка группы
                try:
                    full = await call(functions.channels.GetFullChannelRequest(channel=row["_e"]))
                    row["участников"] = getattr(full.full_chat, "participants_count", "") or ""
                except StopSignal:
                    raise
                except Exception:
                    pass
            try:
                hist = await call(functions.messages.GetHistoryRequest(
                    peer=row["_e"], offset_id=0, offset_date=None, add_offset=0, limit=100, max_id=0, min_id=0,
                    hash=0))
                if channels:
                    row.update(channel_stats(hist.messages, now))
                    del hist  # тексты дальше не идут: из истории канала — только числа
                else:
                    n7, last, authors7 = liveness(hist.messages, now)
                    del hist  # тексты и авторы дальше не идут: из истории — только даты и число авторов
                    row["сообщений за 7 дней"] = n7
                    row["авторов за 7 дней"] = authors7
                    row["последнее сообщение"] = last
                row["читается без вступления"] = "да"
            except StopSignal:
                raise
            except Exception as e:
                row["сообщений за 7 дней"] = ""
                row["авторов за 7 дней"] = ""
                row["последнее сообщение"] = ""
                row["читается без вступления"] = f"нет: {type(e).__name__}"
            await pause(p)
    finally:
        await c.disconnect()
        _mark_run()
    if not found:
        print("групп не найдено — карта не записана; смените слова")
        return 1
    if channels:
        out = new_file(out_dir(p), "карта каналов", ".csv")
        cols = ["группа", "адрес", "участников", "постов за 7 дней", "просмотров в среднем", "просмотров медиана",
                "постов в расчёте просмотров", "рекламных постов", "постов прочитано", "последний пост",
                "читается без вступления", "найдена по"]
        rows = sorted(found.values(), key=lambda r: -(r.get("просмотров в среднем") or 0))
    else:
        out = new_file(out_dir(p), "карта чатов", ".csv")
        cols = ["группа", "адрес", "участников", "сообщений за 7 дней", "авторов за 7 дней", "последнее сообщение",
                "читается без вступления", "найдена по"]
        rows = sorted(found.values(), key=lambda r: -(r.get("сообщений за 7 дней") or 0))
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        wr = csv.writer(f, delimiter=";")
        wr.writerow(cols)
        for r in rows:
            vals = [", ".join(sorted(r[k])) if k == "найдена по" else r.get(k, "") for k in cols]
            wr.writerow([" ".join(str(v).split()) for v in vals])  # без переводов строк в названиях
    with out.open(encoding="utf-8-sig", newline="") as f:
        back = sum(1 for _ in csv.reader(f, delimiter=";")) - 1
    print(f"групп найдено: {len(found)}; записано и прочитано обратно: {back}; файл: {out}")
    return 0 if back == len(found) else 1


def _private_dir(p: Profile) -> Path:
    """Папка для контактов администраторов: задана в профиле и вне git (или закрыта .gitignore)."""
    from lead_catcher.onboard import _ignored, _in_git

    if p.private_dir is None:
        raise ProfileError("в профиле нет private_dir — контакты администраторов писать некуда (нужна папка вне git)")
    d = p.private_dir / dt.date.today().isoformat()
    d.mkdir(parents=True, exist_ok=True)
    repo = _in_git(d.resolve())
    if repo is not None and not _ignored(repo, d.resolve() / "probe.csv"):
        raise ProfileError(f"private_dir {p.private_dir} внутри git-репозитория {repo} и не закрыта .gitignore")
    return d


def _write_csv(f: Path, cols: list[str], rows: list[dict]) -> int:
    with f.open("w", encoding="utf-8-sig", newline="") as fh:
        wr = csv.writer(fh, delimiter=";")
        wr.writerow(cols)
        for r in rows:
            wr.writerow([" ".join(str(r.get(k, "")).split()) for k in cols])
    with f.open(encoding="utf-8-sig", newline="") as fh:
        return sum(1 for _ in csv.reader(fh, delimiter=";")) - 1


CONTACT_RX = re.compile(r"(?<!\w)@\w{4,}|(?:https?://)?t\.me/\S+|(?:\+?\d[\s\-()]*){10,15}")


async def chat_info(p: Profile, acc: Account, handles: list[str]) -> int:
    """Карточки открытых групп для трека «администраторы»: описание группы, привязанный канал, администраторы,
    видимые без вступления. В данные проекта (git) — только признаки: «контакт есть», число администраторов.
    Описание целиком и @адреса администраторов — в private_dir профиля (вне git). Тексты сообщений не читаются."""
    from telethon import functions, types

    priv = _private_dir(p)
    rows, private = [], []
    c = await _connected(acc)
    try:
        for h in handles:
            name = norm_chat(h)
            row = {"адрес": "@" + name, "группа": ""}
            try:
                ent = await c.get_entity(name)
                full = await c(functions.channels.GetFullChannelRequest(channel=ent))
                about = (full.full_chat.about or "").strip()
                row.update({"группа": ent.title or "",
                            "участников": full.full_chat.participants_count or "",
                            "контакт в описании": "да" if CONTACT_RX.search(about) else "нет",
                            "привязанный канал": "да" if getattr(full.full_chat, "linked_chat_id", None) else "нет"})
                admins = []
                try:
                    async for u in c.iter_participants(ent, filter=types.ChannelParticipantsAdmins()):
                        admins.append(("@" + u.username if u.username else "без адреса") + (" (бот)" if u.bot else ""))
                    row["администраторов видно"] = len(admins)
                except StopSignal:
                    raise
                except Exception as e:
                    await handle(p, acc, e)
                    row["администраторов видно"] = f"нет: {type(e).__name__}"
                contacts = ", ".join(dict.fromkeys(m.group(0).strip() for m in CONTACT_RX.finditer(about)))
                private.append({"адрес": "@" + name, "группа": row["группа"], "описание": about,
                                "контакты из описания": contacts, "администраторы": ", ".join(admins)})
            except StopSignal:
                raise
            except Exception as e:
                await handle(p, acc, e)
                row["администраторов видно"] = f"ошибка: {type(e).__name__}"
            rows.append(row)
            print(f"{row['адрес']}: контакт в описании — {row.get('контакт в описании', '?')}, "
                  f"администраторов видно — {row['администраторов видно']}")
            await pause(p, 1.5)
    finally:
        await c.disconnect()
    out = new_file(out_dir(p), "описания чатов", ".csv")
    back = _write_csv(out, ["группа", "адрес", "участников", "контакт в описании", "привязанный канал",
                            "администраторов видно"], rows)
    pout = new_file(priv, "контакты администраторов", ".csv")
    pback = _write_csv(pout, ["группа", "адрес", "описание", "контакты из описания", "администраторы"], private)
    print(f"карточек: {len(rows)}, прочитано обратно {back}; файл: {out}")
    print(f"закрытый файл (вне git): записано {len(private)}, прочитано обратно {pback}; {pout}")
    return 0 if rows and back == len(rows) and pback == len(private) else 1
