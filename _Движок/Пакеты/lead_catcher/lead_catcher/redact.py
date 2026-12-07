"""Обезличивание текста до записи и до модели: почты, ссылки на мессенджеры, @ники и телефоны — пометками.
Имя, ник и номер автора сообщения код не запрашивает вовсе."""
from __future__ import annotations

import re

# с 1.15.1: разделители в номере — любые пробелы (и неразрывные), точки, скобки и все виды дефисов и тире:
# ‐ ‑ ‒ – — ― − ﹣ － (06.12.2026 номер с неразрывными дефисами U+2011 прошёл в выборку необезличенным)
SEP = r"[\s.()\-‐‑‒–—―−﹣－]"
PHONE = re.compile(rf"(?<!\d)(?:\+?\d{SEP}*){{10,15}}(?!\d)")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
NICK = re.compile(r"(?<!\w)@\w{4,}")
LINK = re.compile(r"(?i)(?:tg://\S+|(?:https?://)?(?:www\.|m\.)?(?:t\.me|telegram\.me|wa\.me|vk\.com|vk\.ru|"
                  r"instagram\.com|facebook\.com|fb\.com|ok\.ru|x\.com|twitter\.com|tiktok\.com|youtube\.com|"
                  r"max\.ru|dzen\.ru)/\S+)")
# с 1.16.1: и любые другие адреса с http(s) — профиль на Авито, Профи, сайты частных мастеров (07.12.2026 ссылка на
# профиль Авито с идентификатором человека прошла в ветку)
URL = re.compile(r"(?i)\bhttps?://\S+|\bwww\.\S+")
# с 1.12.1: и списки — «квартиры, 70 и 61», «кв 12, 14» (02.12.2026 список номеров прошёл в выборку)
FLAT = re.compile(r"(?i)\b(?:кв\.?|квартир\w*)[\s,:]*№?\s*\d{1,4}(?:\s*(?:,|и)\s*№?\s*\d{1,4})*\b")


def clean(text: str) -> str:
    text = EMAIL.sub("[почта]", text)
    text = LINK.sub("[ссылка]", text)
    text = URL.sub("[ссылка]", text)
    text = NICK.sub("[ник]", text)
    text = PHONE.sub("[телефон]", text)
    text = FLAT.sub("[квартира]", text)
    return re.sub(r"\s+", " ", text).strip()
