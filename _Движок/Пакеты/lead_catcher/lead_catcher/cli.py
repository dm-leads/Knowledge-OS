"""Команды ловца лидов. Запуск: uv run --project <пакет> python -m lead_catcher --instance <папка экземпляра> <команда>

  onboard --secrets-env P --sessions-dir P --account N:ИМЯ_ID:ИМЯ_HASH [--proxy-env ИМЯ …]   подключить проект
  status                     по каждому номеру: ключи (проба без входа), вход, сессия, последний стоп
  login N                    вход по номеру (телефон, код, пароль вводит человек в терминале)
  check [N]                  жива ли сессия номера (по умолчанию — активного)
  use N                      сделать номер активным (решение человека)
  find-chats СЛОВО|@адрес …  карта открытых групп: название, участники, живость (без текстов);
                             --channels — каналы: подписчики, посты за 7 дней, просмотры, рекламные посты
  chat-info @чат …           описание группы и видимые администраторы (контакты — в private_dir, вне git)
  read-sample @чат[:часы] …  [--hours 24 --max 300]   пробное чтение разрешённых чатов
  search-groups --groups @чат … --words слово …  [--days 365 --limit 30]   поиск по истории разрешённых чатов
  reply --queue ФАЙЛ [--send]  ответ автору вопроса в личку по одобренной очереди (только при outreach.enabled;
                             без --send — сухой прогон); номер — outreach.account
  inbox                      ответы жителей на наши сообщения — в private_dir, сводка обезличенно
  contact-send --queue ФАЙЛ [--send]  сообщение администратору или рекламному боту из белого списка по
                             утверждённому шаблону (только при contact.enabled; без --send — сухой прогон);
                             номер — contact.account
  contact-inbox              ответы администраторов и ботов — в private_dir/контакты, сводка обезличенно
  contact-stop [причина] / contact-resume   стоп-кран контакта: включить / снять (решение человека)
  contact-reply --queue ФАЙЛ [--send]  ответ в начатом диалоге — только тому, кто ответил; текст — утверждённая
                             строка очереди (хэш) или утверждённый шаблон ответа; отправка — при contact.reply.enabled
  contact-reply-stop [причина] / contact-reply-resume   стоп-кран ответов (отдельный от стоп-крана новых адресатов)

Всё, что печатается после загрузки профиля, проходит маску секретов: значения ключей и логин/пароль прокси
заменяются на ***. Код выхода 4 — стоп-сигнал аккаунта (сбор остановлен, номер не переключён).
"""
from __future__ import annotations

import argparse
import asyncio
import io
import sys
from pathlib import Path

from lead_catcher import __version__


class _Masked(io.TextIOBase):
    def __init__(self, inner, mask):
        self.inner, self.mask = inner, mask

    def write(self, s):
        self.inner.write(self.mask(s))
        return len(s)

    def flush(self):
        self.inner.flush()


def _parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="lead_catcher", description=f"Ловец лидов {__version__} — чтение; ответы авторам — только при outreach.enabled; "
                                 "администраторам и ботам — только при contact.enabled")
    ap.add_argument("--instance", required=True, help="папка экземпляра проекта (с profile.yaml)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("onboard")
    o.add_argument("--secrets-env", required=True)
    o.add_argument("--sessions-dir", required=True)
    o.add_argument("--account", action="append", default=[], help="N:ИМЯ_API_ID:ИМЯ_API_HASH")
    o.add_argument("--proxy-env", nargs="*", default=["TG_READER_PROXY_URL"])
    sub.add_parser("status")
    lg = sub.add_parser("login")
    lg.add_argument("n", type=int)
    lg.add_argument("--phone", help="шаг 1 входа в два шага: запросить код (номер не печатается)")
    lg.add_argument("--code", help="шаг 2: код из приложения Telegram")
    lg.add_argument("--resend", action="store_true", help="запросить код другим способом")
    lg.add_argument("--qr", action="store_true", help="вход по QR без кода: сканировать в Telegram на телефоне")
    lg.add_argument("--password", action="store_true", help="облачный пароль — вводит человек в своём терминале")
    lg.add_argument("--keys", type=int, help="диагностика: ключи другого номера для этого входа")
    lg.add_argument("--direct", action="store_true", help="диагностика: без прокси")
    lg.add_argument("--desktop", action="store_true",
                    help="клиент представляется как Telegram Desktop (имя ПК, Windows, язык ru)")
    ck = sub.add_parser("check")
    ck.add_argument("n", type=int, nargs="?")
    u = sub.add_parser("use")
    u.add_argument("n", type=int)
    fc = sub.add_parser("find-chats")
    fc.add_argument("words", nargs="+")
    fc.add_argument("--strict-flood", action="store_true", help="любой FloodWait — стоп прогона")
    fc.add_argument("--channels", action="store_true",
                    help="каналы вместо групп: подписчики, постов за 7 дней, просмотры, рекламных постов (только числа)")
    ci = sub.add_parser("chat-info")
    ci.add_argument("handles", nargs="+")
    rs = sub.add_parser("read-sample")
    rs.add_argument("groups", nargs="+")
    rs.add_argument("--hours", type=int, default=24)
    rs.add_argument("--max", type=int, default=300)
    rs.add_argument("--strict-flood", action="store_true", help="любой FloodWait — стоп прогона (по умолчанию до 5 мин ждём)")
    sg = sub.add_parser("search-groups")
    sg.add_argument("--groups", nargs="+", required=True)
    sg.add_argument("--words", nargs="+", required=True)
    sg.add_argument("--days", type=int, default=365)
    sg.add_argument("--limit", type=int, default=30)
    sg.add_argument("--strict-flood", action="store_true", help="любой FloodWait — стоп прогона")
    sg.add_argument("--day-cap", type=int, default=None, help="дневной потолок текстов ниже профильного (только понизить)")
    th = sub.add_parser("thread")
    th.add_argument("--links", required=True, help="файл: по ссылке t.me/<чат>/<номер> в строке (или CSV с такими ссылками)")
    th.add_argument("--after", type=int, default=99, help="сколько следующих сообщений чата смотреть (до 190)")
    th.add_argument("--strict-flood", action="store_true", help="любой FloodWait — стоп прогона")
    rp = sub.add_parser("reply")
    rp.add_argument("--queue", required=True, help="CSV «;»: ссылка;текст;статус (берутся строки «отправить»)")
    rp.add_argument("--send", action="store_true", help="отправить по-настоящему; без флага — сухой прогон")
    sub.add_parser("inbox")
    cs = sub.add_parser("contact-send")
    cs.add_argument("--queue", required=True, help="CSV «;»: адресат;шаблон;поля;статус (берутся строки «отправить»)")
    cs.add_argument("--send", action="store_true", help="отправить по-настоящему; без флага — сухой прогон")
    sub.add_parser("contact-inbox")
    cst = sub.add_parser("contact-stop")
    cst.add_argument("why", nargs="*", default=["вручную"])
    sub.add_parser("contact-resume")
    cr = sub.add_parser("contact-reply")
    cr.add_argument("--queue", required=True,
                    help="CSV «;»: адресат;шаблон;текст;хэш;ссылки;статус;утвердил;время;ошибка (берутся «отправить»)")
    g = cr.add_mutually_exclusive_group()
    g.add_argument("--send", action="store_true", help="отправить по-настоящему; без флага — сухой прогон")
    g.add_argument("--dry-run", action="store_true", help="сухой прогон (так и без флага)")
    crs = sub.add_parser("contact-reply-stop")
    crs.add_argument("why", nargs="*", default=["вручную"])
    sub.add_parser("contact-reply-resume")
    return ap


async def _status(p) -> int:
    from lead_catcher.accounts import check_session, last_stop, probe_keys, resolve
    from lead_catcher.profile import ProfileError

    print(f"экземпляр: {p.root}; активный номер: {p.active}")
    for n in sorted(p.accounts):
        try:
            acc = resolve(p, n)
        except ProfileError as e:
            print(f"  №{n}: {e}")
            continue
        keys = await probe_keys(acc)
        sess = await check_session(acc, p)
        st = last_stop(p, n)
        mark = " (активный)" if n == p.active else ""
        print(f"  №{n}{mark}: ключи {keys}; сессия {sess}; сеть {acc.net_label}"
              + (f"; последний стоп {st['time']}: {st['kind']}" if st else ""))
    return 0


def main(argv: list[str] | None = None) -> int:
    """Любая ошибка — одной строкой на экран (через маску), а не молча: 21.11.2026 вход падал без текста,
    человек видел «код не пришёл» вместо причины."""
    from lead_catcher.profile import ProfileError
    try:
        return _run(argv)
    except ProfileError as e:
        print(f"ОШИБКА: {e}", file=sys.stderr)
        return 3
    except (KeyboardInterrupt, SystemExit):
        raise
    except Exception as e:  # Telegram, сеть, прокси
        print(f"ОШИБКА Telegram/сети: {type(e).__name__}: {e}", file=sys.stderr)
        return 1
    finally:
        for s in (sys.stdout, sys.stderr):
            try:
                s.flush()
            except Exception:
                pass


def _run(argv: list[str] | None = None) -> int:
    a = _parser().parse_args(argv)
    inst = Path(a.instance)
    if a.cmd == "onboard":
        from lead_catcher.onboard import onboard
        accs = []
        for s in a.account:
            parts = s.split(":")
            if len(parts) != 3 or not parts[0].isdigit():
                raise SystemExit(f"--account {s!r}: нужно N:ИМЯ_API_ID:ИМЯ_API_HASH")
            accs.append((int(parts[0]), parts[1], parts[2]))
        for f in onboard(inst, a.secrets_env, a.sessions_dir, accs, a.proxy_env):
            print("создан:", f)
        print("Дальше: status — проверка ключей; login N — вход (код вводит человек).")
        return 0

    from lead_catcher import profile as P
    p = P.load(inst)
    sys.stdout = _Masked(sys.stdout, p.mask)
    sys.stderr = _Masked(sys.stderr, p.mask)

    if a.cmd == "use":
        if a.n not in p.accounts:
            raise P.ProfileError(f"номера {a.n} нет в accounts")
        P.set_active(inst, a.n)
        print(f"активный номер: {a.n} (был {p.active})")
        return 0
    if a.cmd == "status":
        return asyncio.run(_status(p))

    from lead_catcher import accounts as A
    if a.cmd == "login":
        acc = A.with_overrides(p, A.resolve(p, a.n), a.keys, a.direct, a.desktop)
        keys = f"ключи №{a.keys}" if a.keys is not None else f"ключи №{a.n}"
        print(f"сеть: {acc.net_label}; {keys}" + ("; клиент как Telegram Desktop" if a.desktop else ""))
        if a.qr:
            print(asyncio.run(A.qr_login(acc)))
        elif a.phone:
            print(asyncio.run(A.send_code_step(acc, a.phone, {"keys": a.keys, "direct": a.direct, "desktop": a.desktop})))
        elif a.resend:
            print(asyncio.run(A.resend_code_step(acc)))
        elif a.code or a.password:
            print(asyncio.run(A.code_step(acc, a.code, password=a.password)))
        else:
            print(asyncio.run(A.login(acc)))
        return 0
    if a.cmd == "check":
        acc = A.resolve(p, a.n)
        print(f"№{acc.number}: сессия {asyncio.run(A.check_session(acc, p))}")
        return 0

    if a.cmd in ("reply", "inbox"):
        from lead_catcher import outreach as O
        if p.outreach is None:
            raise P.ProfileError("отправка выключена: в профиле нет outreach.enabled: true (решение человека)")
        acc = A.resolve(p, p.outreach.account)
        print(f"аккаунт №{acc.number} (outreach); сеть: {acc.net_label}")
        if a.cmd == "reply":
            return asyncio.run(O.reply(p, acc, Path(a.queue), send=a.send))
        return asyncio.run(O.inbox(p, acc))

    if a.cmd in ("contact-send", "contact-inbox", "contact-stop", "contact-resume"):
        from lead_catcher import contact as K
        K.cfg(p)
        if a.cmd == "contact-stop":
            print(K.set_stop(p, " ".join(a.why)))
            return 0
        if a.cmd == "contact-resume":
            print(K.clear_stop(p))
            return 0
        acc = A.resolve(p, p.contact.account)
        print(f"аккаунт №{acc.number} (contact); сеть: {acc.net_label}")
        if a.cmd == "contact-send":
            return asyncio.run(K.send(p, acc, Path(a.queue), send=a.send))
        return asyncio.run(K.inbox(p, acc))

    if a.cmd in ("contact-reply", "contact-reply-stop", "contact-reply-resume"):
        from lead_catcher import contact as K
        from lead_catcher import reply as R
        K.cfg(p)
        if a.cmd == "contact-reply-stop":
            print(R.set_reply_stop(p, " ".join(a.why)))
            return 0
        if a.cmd == "contact-reply-resume":
            print(R.clear_reply_stop(p))
            return 0
        acc = A.resolve(p, p.contact.account)
        print(f"аккаунт №{acc.number} (contact-reply); сеть: {acc.net_label}")
        return asyncio.run(R.reply(p, acc, Path(a.queue), send=a.send))

    from lead_catcher import collect as C
    acc = A.resolve(p, None)
    print(f"аккаунт №{acc.number}; сеть: {acc.net_label}")
    if a.cmd == "find-chats":
        return asyncio.run(C.find_chats(p, acc, a.words, strict=a.strict_flood, channels=a.channels))
    if a.cmd == "chat-info":
        return asyncio.run(C.chat_info(p, acc, a.handles))
    if a.cmd == "read-sample":
        return asyncio.run(C.read_sample(p, acc, a.groups, a.hours, a.max, strict=a.strict_flood))
    if a.cmd == "thread":
        txt = Path(a.links).read_text(encoding="utf-8-sig")
        links = list(dict.fromkeys(m.group(0) for m in C.LINK_RE.finditer(txt)))
        print(f"ссылок на сообщения: {len(links)}")
        return asyncio.run(C.threads(p, acc, links, a.after, strict=a.strict_flood))
    if a.cmd == "search-groups":
        return asyncio.run(C.search_groups(p, acc, a.groups, a.words, a.days, a.limit, strict=a.strict_flood,
                                           day_cap=a.day_cap))
    return 2
