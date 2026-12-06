"""Профиль экземпляра проекта (profile.yaml) и файл секретов.

В профиле — только имена переменных и пути; значения ключей читаются из файла секретов проекта и не печатаются.
Пути в профиле — абсолютные или относительно папки экземпляра.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

SCHEMA = 1
PROFILE_NAME = "profile.yaml"
_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class ProfileError(SystemExit):
    """Ошибка профиля: сообщение для человека, код выхода 2."""

    def __init__(self, msg: str):
        super().__init__(f"профиль: {msg}")
        self.code = 2


def read_env_file(path: Path) -> dict[str, str]:
    """KEY=VALUE построчно; комментарии и пустые строки пропускаются; кавычки снимаются."""
    out: dict[str, str] = {}
    if not path.is_file():
        raise ProfileError(f"нет файла секретов {path}")
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        s = line.strip()
        if not s or s.startswith("#") or "=" not in s:
            continue
        k, v = s.split("=", 1)
        k = k.strip()
        if k.startswith("export "):
            k = k[7:].strip()
        out[k] = v.strip().strip('"').strip("'")
    return out


@dataclass(frozen=True)
class AccountSpec:
    number: int
    api_id_var: str
    api_hash_var: str
    session: str
    proxy_var: str | None = None


@dataclass(frozen=True)
class Outreach:
    """Ответ автору вопроса в личку (этап «Касание»). Выключено, пока в профиле нет outreach.enabled: true."""
    account: int
    required_phrase: str          # кто пишет — в первой фразе; без неё сообщение не уходит
    per_day: int = 10             # новых людей в сутки на номер
    interval_s: tuple[int, int] = (240, 720)
    window: tuple[int, int] = (10, 20)   # часы отправки, местное время
    utc_offset_hours: int = 3
    max_age_days: int = 14
    max_chars: int = 450


def _outreach(d: dict | None, accs: dict) -> Outreach | None:
    if not d or not d.get("enabled"):
        return None
    n = d.get("account")
    if n not in accs:
        raise ProfileError(f"outreach.account={n!r} — такого номера нет в accounts")
    phrase = str(d.get("required_phrase") or "").strip()
    if len(phrase) < 10:
        raise ProfileError("outreach.required_phrase — фраза «кто пишет» (от 10 знаков) обязательна")
    iv = d.get("interval_s", [240, 720])
    win = d.get("window", [10, 20])
    o = Outreach(int(n), phrase, int(d.get("per_day", 10)), (int(iv[0]), int(iv[1])), (int(win[0]), int(win[1])),
                 int(d.get("utc_offset_hours", 3)), int(d.get("max_age_days", 14)), int(d.get("max_chars", 450)))
    if not (1 <= o.per_day <= 50):
        raise ProfileError("outreach.per_day — от 1 до 50")
    if not (60 <= o.interval_s[0] <= o.interval_s[1]):
        raise ProfileError("outreach.interval_s — [от, до] секунд, от не меньше 60")
    if not (0 <= o.window[0] < o.window[1] <= 24):
        raise ProfileError("outreach.window — [час начала, час конца]")
    return o


@dataclass(frozen=True)
class Reply:
    """Ответы в начатых диалогах (contact-reply, дополнение ADR-0010 от 02.12.2026). Отправка — только при
    contact.reply.enabled: true; сухой прогон работает и без него, с этими же пределами."""
    enabled: bool = False
    per_day: int = 100            # ответов ловца в сутки (ручные не входят), местные сутки — решение 02.12.2026
    per_hour: int = 20            # то же за последние 60 минут
    interval_s: tuple[int, int] = (30, 90)
    max_chars: int = 900


def _reply(d: dict | None, max_chars: int) -> Reply:
    d = d or {}
    iv = d.get("interval_s", [30, 90])
    r = Reply(bool(d.get("enabled", False)), int(d.get("per_day", 100)), int(d.get("per_hour", 20)),
              (int(iv[0]), int(iv[1])), int(d.get("max_chars", min(900, max_chars))))
    if not (1 <= r.per_day <= 200):
        raise ProfileError("contact.reply.per_day — от 1 до 200")
    if not (1 <= r.per_hour <= min(40, r.per_day)):
        raise ProfileError("contact.reply.per_hour — от 1 до 40 и не больше per_day")
    if not (30 <= r.interval_s[0] <= r.interval_s[1]):
        raise ProfileError("contact.reply.interval_s — [от, до] секунд, от не меньше 30")
    if not (50 <= r.max_chars <= min(900, max_chars)):
        raise ProfileError("contact.reply.max_chars — от 50 до 900 и не больше contact.max_chars")
    return r


@dataclass(frozen=True)
class Contact:
    """Контакт с администраторами и рекламными ботами чатов (ADR-0010). Выключено, пока нет contact.enabled: true."""
    account: int
    required_phrase: str          # кто пишет — в каждом сообщении администратору
    templates: Path               # папка шаблонов экземпляра (*.txt с «утверждено: …»)
    per_day: int = 5              # новых адресатов в сутки на номер
    interval_s: tuple[int, int] = (240, 720)
    window: tuple[int, int] = (10, 20)
    utc_offset_hours: int = 3
    repeat_after_days: int = 3    # повтор администратору — не раньше
    max_touches: int = 2          # касаний одного администратора всего
    bot_max_messages: int = 10    # сообщений боту за диалог
    max_chars: int = 900
    first_max_chars: int = 300    # первое касание администратора — короткий вопрос, не «портянка» (01.12.2026)
    reply: Reply = Reply()        # ответы в начатых диалогах (02.12.2026)


def _contact(d: dict | None, accs: dict, root: Path) -> Contact | None:
    if not d or not d.get("enabled"):
        return None
    n = d.get("account")
    if n not in accs:
        raise ProfileError(f"contact.account={n!r} — такого номера нет в accounts")
    phrase = str(d.get("required_phrase") or "").strip()
    if len(phrase) < 10:
        raise ProfileError("contact.required_phrase — фраза «кто пишет» (от 10 знаков) обязательна")
    iv = d.get("interval_s", [240, 720])
    win = d.get("window", [10, 20])
    o = Contact(int(n), phrase, _path(root, d.get("templates", "templates"), "contact.templates"),
                int(d.get("per_day", 5)), (int(iv[0]), int(iv[1])), (int(win[0]), int(win[1])),
                int(d.get("utc_offset_hours", 3)), int(d.get("repeat_after_days", 3)), int(d.get("max_touches", 2)),
                int(d.get("bot_max_messages", 10)), int(d.get("max_chars", 900)),
                int(d.get("first_max_chars", 300)), _reply(d.get("reply"), int(d.get("max_chars", 900))))
    if not (1 <= o.per_day <= 15):
        raise ProfileError("contact.per_day — от 1 до 15 новых адресатов в сутки")
    if not (60 <= o.interval_s[0] <= o.interval_s[1]):
        raise ProfileError("contact.interval_s — [от, до] секунд, от не меньше 60")
    if not (0 <= o.window[0] < o.window[1] <= 24):
        raise ProfileError("contact.window — [час начала, час конца]")
    if o.repeat_after_days < 3:
        raise ProfileError("contact.repeat_after_days — не меньше 3")
    if not (1 <= o.max_touches <= 2):
        raise ProfileError("contact.max_touches — 1 или 2")
    if not (1 <= o.bot_max_messages <= 20):
        raise ProfileError("contact.bot_max_messages — от 1 до 20")
    if not (100 <= o.max_chars <= 1500):
        raise ProfileError("contact.max_chars — от 100 до 1500")
    if not (100 <= o.first_max_chars <= min(600, o.max_chars)):
        raise ProfileError("contact.first_max_chars — от 100 до 600 и не больше max_chars")
    return o


@dataclass
class Profile:
    root: Path
    secrets_env: Path
    sessions_dir: Path
    data_dir: Path
    allowed_chats: Path
    questions: Path | None
    proxy_env: list[str]
    active: int
    accounts: dict[int, AccountSpec]
    seconds_between_requests: float = 3.0
    messages_per_day: int = 500
    resolve_max_per_run: int = 40     # find-chats: @адресов за прогон (02.12.2026: FloodWait 6657 с после 121 подряд)
    resolve_min_gap_min: int = 30     # find-chats: пауза между прогонами по @адресам, минут
    resolve_max_per_day: int = 100    # find-chats: @адресов на номер за местные сутки (03.12.2026: FloodWait 72859 с на 186-м)
    request_timeout_s: int = 120      # search-groups, find-chats: предел на один запрос (06.12.2026: поиск висел 4+ ч)
    run_timeout_min: int = 90         # search-groups, find-chats: предел на весь прогон
    private_dir: Path | None = None   # контакты администраторов и полные описания — вне git
    outreach: "Outreach | None" = None  # ответы авторам вопросов; None — отправка выключена
    contact: "Contact | None" = None    # администраторы и боты чатов из белого списка; None — выключено
    _env: dict[str, str] | None = field(default=None, repr=False)

    # --- секреты ---
    def env(self) -> dict[str, str]:
        if self._env is None:
            self._env = read_env_file(self.secrets_env)
        return self._env

    def lookup(self, name: str) -> str:
        """Значение переменной: сначала файл секретов проекта, затем окружение процесса."""
        return self.env().get(name) or os.environ.get(name, "")

    def secret_values(self) -> list[str]:
        """Все значения, которые нельзя печатать: ключи аккаунтов и адреса прокси с логином и паролем."""
        names: set[str] = set(self.proxy_env)
        for a in self.accounts.values():
            names.update({a.api_id_var, a.api_hash_var})
            if a.proxy_var:
                names.add(a.proxy_var)
        vals = []
        for n in names:
            v = self.lookup(n)
            if v:
                vals.append(v)
                from urllib.parse import parse_qs, unquote, urlsplit
                try:
                    u = urlsplit(v)
                    vals += [unquote(x) for x in (u.username, u.password) if x]
                    vals += [x for xs in parse_qs(u.query).get("secret", []) for x in [xs]]  # MTProto
                except ValueError:
                    pass
        return sorted({v for v in vals if len(v) >= 3}, key=len, reverse=True)

    def mask(self, text: str) -> str:
        for v in self.secret_values():
            text = text.replace(v, "***")
        return text

    # --- разрешённые чаты ---
    def allowed(self) -> set[str]:
        if not self.allowed_chats.is_file():
            return set()
        out = set()
        for line in self.allowed_chats.read_text(encoding="utf-8-sig").splitlines():
            s = line.split("#", 1)[0].strip()
            if s:
                out.add(norm_chat(s))
        return out


def split_window(s: str) -> tuple[str, int | None]:
    """«@чат:72» → ("@чат", 72); ссылки https://t.me/… с двоеточием схемы не режутся."""
    head, sep, tail = s.rpartition(":")
    if sep and tail.isdigit() and not head.endswith(("http", "https")):
        return head, int(tail)
    return s, None


def norm_chat(s: str) -> str:
    s = s.strip()
    s = re.sub(r"^(?:https?://)?(?:t\.me|telegram\.me)/", "", s)
    return s.lstrip("@").split("/")[0].lower()


def _path(root: Path, v, what: str, required: bool = True) -> Path | None:
    if v in (None, ""):
        if required:
            raise ProfileError(f"нет поля {what}")
        return None
    p = Path(os.path.expandvars(os.path.expanduser(str(v))))
    return p if p.is_absolute() else (root / p)


def load(instance_dir: str | Path) -> Profile:
    root = Path(instance_dir).resolve()
    f = root / PROFILE_NAME
    if not f.is_file():
        raise ProfileError(f"нет {f} — подключите проект командой onboard")
    d = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
    if d.get("schema") != SCHEMA:
        raise ProfileError(f"schema {d.get('schema')!r}, пакет понимает {SCHEMA}")
    accs: dict[int, AccountSpec] = {}
    for k, v in (d.get("accounts") or {}).items():
        try:
            n = int(k)
        except (TypeError, ValueError):
            raise ProfileError(f"номер аккаунта {k!r} — не число")
        v = v or {}
        for fld in ("api_id", "api_hash"):
            if not _NAME.match(str(v.get(fld, ""))):
                raise ProfileError(f"аккаунт {n}: {fld} — имя переменной, не значение")
        sess = str(v.get("session") or f"tg_reader_{n}")
        if not re.fullmatch(r"[\w\-]+", sess):
            raise ProfileError(f"аккаунт {n}: session — имя файла без пути")
        pv = v.get("proxy")
        if pv is not None and not _NAME.match(str(pv)):
            raise ProfileError(f"аккаунт {n}: proxy — имя переменной")
        accs[n] = AccountSpec(n, v["api_id"], v["api_hash"], sess, pv)
    if not accs:
        raise ProfileError("нет ни одного аккаунта в accounts")
    sessions = [a.session for a in accs.values()]
    if len(set(sessions)) != len(sessions):
        raise ProfileError("у двух номеров одна сессия — у каждого номера своя")
    active = d.get("active")
    if active not in accs:
        raise ProfileError(f"active={active!r} — такого номера нет в accounts")
    pace = d.get("pace") or {}
    rmax, rgap = int(pace.get("resolve_max_per_run", 40)), int(pace.get("resolve_min_gap_min", 30))
    if not (1 <= rmax <= 60):
        raise ProfileError("pace.resolve_max_per_run — от 1 до 60 @адресов за прогон")
    if rgap < 10:
        raise ProfileError("pace.resolve_min_gap_min — не меньше 10 минут между прогонами")
    rto, runto = int(pace.get("request_timeout_s", 120)), int(pace.get("run_timeout_min", 90))
    if not (10 <= rto <= 600) or not (5 <= runto <= 240):
        raise ProfileError("pace.request_timeout_s — от 10 до 600 с; pace.run_timeout_min — от 5 до 240 мин")
    rday = int(pace.get("resolve_max_per_day", 100))
    if not (1 <= rday <= 120):
        raise ProfileError("pace.resolve_max_per_day — от 1 до 120 @адресов на номер за сутки (стопы 121 и 186)")
    proxy_env = d.get("proxy_env") or []
    if not isinstance(proxy_env, list):
        raise ProfileError("proxy_env — список имён переменных в квадратных скобках")
    if any(not _NAME.match(str(x)) for x in proxy_env):
        raise ProfileError("proxy_env — список имён переменных")
    return Profile(
        root=root,
        secrets_env=_path(root, d.get("secrets_env"), "secrets_env"),
        sessions_dir=_path(root, d.get("sessions_dir"), "sessions_dir"),
        data_dir=_path(root, d.get("data_dir", "data"), "data_dir"),
        allowed_chats=_path(root, d.get("allowed_chats", "allowed_chats.txt"), "allowed_chats"),
        questions=_path(root, d.get("questions"), "questions", required=False),
        proxy_env=[str(x) for x in proxy_env],
        active=int(active),
        accounts=accs,
        seconds_between_requests=float(pace.get("seconds_between_requests", 3)),
        messages_per_day=int(pace.get("messages_per_day_to_model", 500)),
        resolve_max_per_run=rmax,
        resolve_min_gap_min=rgap,
        resolve_max_per_day=rday,
        request_timeout_s=rto,
        run_timeout_min=runto,
        private_dir=_path(root, d.get("private_dir"), "private_dir", required=False),
        outreach=_outreach(d.get("outreach"), accs),
        contact=_contact(d.get("contact"), accs, root),
    )


def set_active(instance_dir: str | Path, number: int) -> None:
    """Меняет только строку active: в profile.yaml, сохраняя комментарии и переводы строк."""
    f = Path(instance_dir).resolve() / PROFILE_NAME
    raw = f.read_bytes().decode("utf-8")
    new, n = re.subn(r"(?m)^active:[^\r\n]*", f"active: {number}", raw, count=1)
    if n != 1:
        raise ProfileError("в профиле нет строки active:")
    f.write_bytes(new.encode("utf-8"))
