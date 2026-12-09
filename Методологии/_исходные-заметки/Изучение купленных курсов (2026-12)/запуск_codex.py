"""Запуск Codex-читателя на один курс по «Промпту 2» (изучение купленных курсов, 12.2026).

    python запуск_codex.py <ВОЛНА> "<папка курса в D:\\Курсы>" [--model gpt-6.2-sol] [--max-runs 8]

Собирает промпт из файла промптов (шаблон «Промпт 2» + строка «Что ищем» для курса), кладёт его в
<рабочая папка>\\_запуск\\промпт.txt, проверяет лимиты (kos_codex_limits.py), запускает самую свежую копию
codex.exe, пишет лог и итог в _запуск\\ и строку расхода в _запуск\\расход.txt.
Повторный запуск того же курса продолжает с точки возврата (так устроен промпт). Скрипт сам перезапускает Codex,
пока в реестре уменьшается число «не прочитан» (модель иногда завершает ответ раньше времени), но не больше
--max-runs раз.
Код выхода: 0 — Codex завершился; 2 — порог лимитов, не запускали; иное — ошибка Codex.
"""
import argparse
import datetime as dt
import glob
import os
import re
import subprocess
import sys

BATCH = """

Пакетный режим: человека рядом нет, отвечать на вопросы некому. Не завершай ответ, пока в реестре есть строки
«не прочитан» — читай файл за файлом до конца курса. Остановиться можно только если кончается контекст: тогда
допиши текущий файл, обнови реестр и точку возврата.
"""

HERE = os.path.dirname(os.path.abspath(__file__))
PROMPTS = os.path.join(HERE, "Промпт — Изучение купленных курсов (Codex, Antigravity, чаты Claude).md")
LIMITS = r"D:\Knowledge-OS\_Движок\Инструменты\kos_codex_limits.py"


def build_prompt(wave, course):
    text = open(PROMPTS, encoding="utf-8").read()
    start = text.index("## Промпт 2. Читатель курса")
    body_start = text.index("```text", start) + len("```text\n")
    template = text[body_start:text.index("```", body_start)]
    row = next((line for line in text.splitlines() if f"`{course}`" in line and line.startswith("|")), None)
    if not row:
        sys.exit(f"нет строки «Что ищем» для курса: {course}")
    what = [c.strip() for c in row.strip("|").split("|")][-1]
    short = course.replace(" — только текст", "")
    prompt = template.replace(f"<ВОЛНА> <КУРС>", f"{wave} {short}").replace("<КУРС>", course)
    prompt = prompt.replace("<ВОЛНА>", wave).replace("<ЧТО ИЩЕМ>", what)
    left = set(re.findall(r"<[А-ЯA-Z ]+>", prompt))
    if left:
        sys.exit(f"не подставлено: {left}")
    return prompt + BATCH, os.path.join(HERE, f"{wave} {short}")


def unread(work):
    path = os.path.join(work, "Реестр покрытия.md")
    if not os.path.exists(path):
        return None
    return open(path, encoding="utf-8").read().count("не прочитан")


def limits():
    out = subprocess.run([sys.executable, "-I", LIMITS, "--max-5h", "97", "--max-week", "97"], capture_output=True)
    return out.returncode, out.stdout.decode("utf-8", "replace").splitlines()[0] if out.stdout else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("wave")
    ap.add_argument("course")
    ap.add_argument("--model", default="gpt-6.2-sol")
    ap.add_argument("--max-runs", type=int, default=8)
    a = ap.parse_args()
    prompt, work = build_prompt(a.wave, a.course)
    run_dir = os.path.join(work, "_запуск")
    os.makedirs(run_dir, exist_ok=True)
    with open(os.path.join(run_dir, "промпт.txt"), "w", encoding="utf-8") as fh:
        fh.write(prompt)
    rc = 0
    for run in range(1, a.max_runs + 1):
        left_before = unread(work)
        code, before = limits()
        if code == 2:
            print("порог лимитов:", before)
            return 2
        codex = max(glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\OpenAI\Codex\bin\*\codex.exe")),
                    key=os.path.getmtime)
        started = dt.datetime.now()
        with open(os.path.join(run_dir, "лог.txt"), "a", encoding="utf-8") as log:
            log.write(f"\n===== запуск {run}, {started:%d.%m %H:%M} =====\n")
            log.flush()
            rc = subprocess.run([codex, "exec", "-m", a.model, "-C", r"D:\Knowledge-OS", "--add-dir", r"D:\Курсы",
                                 "-s", "workspace-write", "--skip-git-repo-check",
                                 "-o", os.path.join(run_dir, "итог.md"), prompt],
                                stdout=log, stderr=subprocess.STDOUT).returncode
        _, after = limits()
        left_after = unread(work)
        line = (f"{started:%d.%m %H:%M}–{dt.datetime.now():%H:%M} | запуск {run} | {a.model} | exit {rc} | "
                f"не прочитан: {left_before} → {left_after} | до: {before} | после: {after}\n")
        with open(os.path.join(run_dir, "расход.txt"), "a", encoding="utf-8") as fh:
            fh.write(line)
        print(line.strip(), flush=True)
        if rc != 0 or left_after == 0:
            break
        if left_before is not None and left_after is not None and left_after >= left_before:
            print("нет продвижения — остановка", flush=True)
            break
    return rc


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
