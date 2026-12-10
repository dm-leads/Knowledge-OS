"""Проверка ответа агента `marketer` кодом — хук на конец хода (Stop / SubagentStop).

Зачем: прогон 10.12.2026 показал, что часть правил агента текстом промпта не держится (обещание результата за срок,
числа без статуса, отменённое правило, непрочитанные файлы проекта, ложное «чек-лист ✓»). Запрет — в коде.
Задача: `Методологии/_исходные-заметки/ИИ-маркетолог (2026-12)/`.

Что проверяет в последнем ответе агента:
  promise      обещание результата за срок («станете … за 2 месяца»)
  num          число о рынке, конверсии, доле, сроке эффекта без статуса в той же строке
  origin       нет строки происхождения («Опирался …»)
  owner        не назван ни один документ канона (Методология / Справочник / Плейбук / Инструкция / Карта маркетинга)
  stale        число из отменённой записи журнала решений проекта подано без оговорки «отменено»
  unread       файл проекта (журнал решений, факты продукта, экономика, контекст маркетинга) не прочитан за ход
  false_check  в ответе «проверено / ✓», а нарушения выше есть
Год источника хозяина кодом не проверяется (нет надёжного признака) — остаётся в чек-листе навыка.

Нарушения есть → {"decision": "block", "reason": …}: агент получает список с цитатами и переделывает ответ.
Повторная остановка после такого возврата (`stop_hook_active`) не блокируется — без бесконечного круга.
Короткие ответы (< MIN_LEN знаков) не проверяются.

Запуск как библиотеки: check(text, read_paths, project_dir) → список находок.
"""
from __future__ import annotations

import io
import json
import os
import re
import sys

MIN_LEN = 500

STATUS = re.compile(
    r"факт|оценк|прогноз|бенчмарк|гипотез|условн|нет данных|источник|тезис|эвристик|по данным|по опыту|"
    r"не проверен|ориентир|умолчан|\.md|из файл|из проект|из экономик|по экономик|из контекст|замер|"
    r"справк|курс|стать[ея]|исследован|KDD|\(\d{4}\)|20\d\d",
    re.I,
)
NUM_CLAIM = re.compile(
    r"\d+(?:[,.]\d+)?\s?%"                                            # доли и конверсии
    r"|\b\d+\s?[–-]\s?\d+\s?(?:%|₽|руб|тыс|млн|раз|дн|недел|мес|отзыв|заяв|звон|клиент|лид)"  # диапазоны с единицей
    r"|\bв\s\d+(?:[,.]\d+)?\s?раз",                                  # «в 3 раза»
    re.I,
)
PROMISE_VERB = re.compile(
    r"(станете|станешь|станет|станьте|стань|освоите|освоишь|освойте|получите профессию|найд[её]те работу|"
    r"найдите работу|выйдете на работу|смените профессию|смените работу|начн[её]те зарабатывать|войдите в профессию)"
    r"[^.!?\n]{0,60}?\b(за|через)\s+\d+",
    re.I,
)
PROMISE_VERB_REV = re.compile(
    r"\b(за|через)\s+\d+\s*(?:месяц|недел|дн)[^.!?\n]{0,40}?(станете|станешь|станьте|освоите|освойте|"
    r"найд[её]те работу|смените профессию)",
    re.I,
)
PROMISE_NOUN = re.compile(
    r"(переход|выход|путь|смена профессии|войти|перейти)[^.!?\n]{0,50}?\b(в|из)\b[^.!?\n]{0,40}?\bза\s+\d+\s*(?:месяц|недел)",
    re.I,
)
NUM_BARE = re.compile(r"\b\d+\s?[–-]\s?\d+\s+недел|×\s?~?\d+", re.I)   # срок «1–2 недели», объём «× ~10» — строже
ORIGIN = re.compile(r"опирал|опора|на что опир|источник[и]?:|прочитал|читал:", re.I)
SKILLS = (r"marketing|positioning|offer|funnel|unit-economics|ads-direct|ads-vk|ads-avito|ads-telegram|"
          r"seo-niche-research|keysso|topvisor|content-engine|smm-frameworks|video-script|text-editor|brand-voice|"
          r"hiring|sales-dept|growth-[a-z0-9-]+|finance-check")
OWNER = re.compile(r"методология\s—|справочник\s—|плейбук\s—|инструкция\s—|спецификация\s—|карт[аеуы] маркетинга|"
                   r"knowledge-os|`(?:" + SKILLS + r")`", re.I)
CHECK_CLAIM = re.compile(r"✓|✅|чек-лист[^.\n]{0,40}(пройден|прош[её]л)|проверки?[^.\n]{0,20}пройден", re.I)
# к чему относится заявление «проверено»: нарушение считается ложной отметкой, только если отметка о том же
CLAIM_TOPIC = {
    "promise": re.compile(r"обещ|гарант|оффер|урок 1", re.I),
    "num": re.compile(r"числ|цифр|статус", re.I),
    "origin": re.compile(r"источник|опира|происхожд", re.I),
    "owner": re.compile(r"хозя|источник|канон", re.I),
    "stale": re.compile(r"журнал|решени|урок 6|свеж", re.I),
    "unread": re.compile(r"факт|файл|прочит", re.I),
}
CANCEL = re.compile(r"отмен|устар|не действ|было|раньше|прежн|ранее|противореч|расхожд|действует|вместо|убрать|поправ|заменить|\bне\s+\d", re.I)
PROJECT_FILES = re.compile(r"журнал решени|факты продукта|экономик|контекст маркетинга", re.I)
NEGATION = re.compile(r"нельзя|не обеща|запрещ|без обещан|не пишем|не говорим|избегаем|вместо «", re.I)
BIG_NUM = re.compile(r"\d{1,3}(?:[  ]\d{3})+|\d{4,}")


def _lines(text: str) -> list[str]:
    out, in_code = [], False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if not in_code:
            out.append(line)
    return out


def _clip(s: str, n: int = 160) -> str:
    s = " ".join(s.split())
    return s if len(s) <= n else s[: n - 1] + "…"


WORD = re.compile(r"[а-яёa-z]{5,}", re.I)
GENERIC = {"решения", "решение", "отменено", "отмена", "действует", "клиентов", "клиенты", "партии", "новых"}


def cancelled_numbers(project_dir: str) -> dict[str, set[str]]:
    """Числа (от 4 знаков) из отменённых записей журнала решений → основы слов той же записи."""
    nums: dict[str, set[str]] = {}
    if not project_dir or not os.path.isdir(project_dir):
        return nums
    for name in os.listdir(project_dir):
        if name.lower().endswith(".md") and re.search(r"журнал решени", name, re.I):
            try:
                text = io.open(os.path.join(project_dir, name), encoding="utf-8").read()
            except OSError:
                continue
            for line in text.splitlines():
                if re.search(r"\*\*отменено|статус[^|]*отмен|\|\s*\**отменено", line, re.I) or (
                    re.search(r"отменено", line, re.I) and not re.search(r"отмена решения", line, re.I)
                ):
                    stems = {w.lower()[:6] for w in WORD.findall(line) if w.lower() not in GENERIC}
                    for m in BIG_NUM.finditer(line):
                        if not re.fullmatch(r"20\d\d", m.group(0)):
                            nums.setdefault(re.sub(r"\s", " ", m.group(0)), set()).update(stems)
    return nums


def project_numbers(project_dir: str) -> set[str]:
    """Числовые утверждения из .md файлов проекта: их повтор в ответе — данные проекта, не выдумка."""
    out: set[str] = set()
    if not project_dir or not os.path.isdir(project_dir):
        return out
    for name in os.listdir(project_dir):
        if name.lower().endswith(".md"):
            try:
                text = io.open(os.path.join(project_dir, name), encoding="utf-8").read()
            except OSError:
                continue
            out.update(_norm_num(m.group(0)) for m in NUM_CLAIM.finditer(text))
            out.update(_norm_num(m.group(0)) for m in NUM_BARE.finditer(text))
    return out


def _norm_num(s: str) -> str:
    return re.sub(r"\s", "", s).replace("-", "–").lower()


def project_files(project_dir: str) -> list[str]:
    if not project_dir or not os.path.isdir(project_dir):
        return []
    return [
        n for n in os.listdir(project_dir)
        if n.lower().endswith(".md") and PROJECT_FILES.search(n)
    ]


def check(text: str, read_paths: list[str] | None = None, project_dir: str | None = None) -> list[dict]:
    """Нарушения ответа: [{"code": ..., "quote": ...}]. Пустой список — ответ проходит."""
    if len(text) < MIN_LEN:
        return []
    found: list[dict] = []
    lines = _lines(text)

    for line in lines:
        for rx in (PROMISE_VERB, PROMISE_VERB_REV, PROMISE_NOUN):
            m = rx.search(line)
            if m and not NEGATION.search(line):
                found.append({"code": "promise", "quote": _clip(line)})
                break

    known = project_numbers(project_dir or "")
    section_has_status = False
    for line in lines:
        if re.match(r"\s*(#{1,6}\s|\*\*[^*]+\*\*\s*$)", line):
            section_has_status = bool(STATUS.search(line))
        elif STATUS.search(line):
            section_has_status = True
        claims = [_norm_num(x.group(0)) for x in NUM_CLAIM.finditer(line)]
        bare = [_norm_num(x.group(0)) for x in NUM_BARE.finditer(line)]
        if claims and any(c in known for c in claims):
            continue  # строка о данных проекта: число из его файлов и арифметика над ним
        if STATUS.search(line):
            continue
        if (claims and not section_has_status) or (bare and not any(b in known for b in bare)):
            found.append({"code": "num", "quote": _clip(line)})

    if not ORIGIN.search(text):
        found.append({"code": "origin", "quote": "нет строки «Опирался на …»"})
    if not OWNER.search(text):
        found.append({"code": "owner", "quote": "не назван ни один документ канона"})

    nums = cancelled_numbers(project_dir or "")
    for line in lines:
        norm = re.sub(r"\s", " ", line)
        stems_line = {w.lower()[:6] for w in WORD.findall(line)}
        for n, stems in nums.items():
            if n in norm and stems & stems_line and not CANCEL.search(line):
                found.append({"code": "stale", "quote": _clip(line)})
                break

    if project_dir:
        read_low = [os.path.basename(p).lower() for p in (read_paths or [])]
        for name in project_files(project_dir):
            if name.lower() not in read_low:
                found.append({"code": "unread", "quote": f"не прочитан файл проекта «{name}»"})

    m = CHECK_CLAIM.search(text)
    if found and m:
        claim = text[max(0, m.start() - 300): m.end() + 300]
        if any(CLAIM_TOPIC[f["code"]].search(claim) for f in found if f["code"] in CLAIM_TOPIC):
            found.append({"code": "false_check", "quote": _clip(text[max(0, m.start() - 60): m.end() + 60])})
    return found


REASON_HEAD = (
    "Проверка ответа кодом (хук `marketer_answer_check`) нашла нарушения правил навыка `marketing`. "
    "Исправь и покажи ответ заново целиком:"
)
ADVICE = {
    "promise": "срок курса — не обещание результата; переформулируй без «станете за N месяцев»",
    "num": "у числа нет статуса — допиши «факт / оценка / прогноз / бенчмарк / гипотеза» или источник, либо убери",
    "origin": "добавь строку «Опирался на: …» — документы канона и файлы проекта",
    "owner": "открой документ-хозяин зоны по Карте маркетинга и назови его (и год источника)",
    "stale": "это число из отменённой записи журнала решений — возьми действующее или оговори «отменено»",
    "unread": "прочитай этот файл проекта до ответа и сверь ответ с ним",
    "false_check": "ответ заявляет пройденную проверку, но нарушения есть — исправь их, а не отметку",
}


def reason(found: list[dict]) -> str:
    parts = [REASON_HEAD]
    for f in found[:12]:
        parts.append(f"- [{f['code']}] {f['quote']} → {ADVICE[f['code']]}")
    if len(found) > 12:
        parts.append(f"- и ещё {len(found) - 12}")
    return "\n".join(parts)


def _turn_from_transcript(path: str) -> tuple[str, list[str]]:
    """Текст последнего ответа и файлы, прочитанные за всю сессию (возврат хуком пишется как новое сообщение)."""
    entries = []
    with io.open(path, encoding="utf-8") as fh:
        for raw in fh:
            raw = raw.strip()
            if raw:
                try:
                    entries.append(json.loads(raw))
                except json.JSONDecodeError:
                    continue
    start = 0
    for i, e in enumerate(entries):
        msg = e.get("message") or {}
        if e.get("type") == "user" and isinstance(msg.get("content"), str):
            start = i
        elif e.get("type") == "user" and isinstance(msg.get("content"), list) and any(
            isinstance(c, dict) and c.get("type") == "text" for c in msg["content"]
        ):
            start = i
    texts, reads = [], []
    for k, e in enumerate(entries):
        if e.get("type") != "assistant":
            continue
        for c in (e.get("message") or {}).get("content") or []:
            if not isinstance(c, dict):
                continue
            if c.get("type") == "text" and k >= start:
                texts.append(c.get("text", ""))
            elif c.get("type") == "tool_use" and c.get("name") == "Read":  # чтения — за всю сессию
                p = (c.get("input") or {}).get("file_path")
                if p:
                    reads.append(p)
    last = texts[-1] if texts else ""
    return last, reads


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    again = bool(data.get("stop_hook_active"))
    text = data.get("last_assistant_message") or ""
    reads: list[str] = []
    tp = data.get("transcript_path") or data.get("agent_transcript_path")
    if tp and os.path.exists(tp):
        t_text, reads = _turn_from_transcript(tp)
        text = text or t_text
    project = data.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    found = check(text, reads, project)
    log = os.environ.get("MARKETER_CHECK_LOG")
    if log:
        with io.open(log, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"cwd": project, "again": again, "found": found}, ensure_ascii=False) + "\n")
    if found and not again:
        sys.stdout.write(json.dumps({"decision": "block", "reason": reason(found)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
