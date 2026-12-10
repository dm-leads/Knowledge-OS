"""Точность хука marketer_answer_check против эталонной разметки ответов прогона (Antigravity, А11, 10.12.2026).

Запуск: py -3 marketer_check_eval.py [папка задачи]. Печатает по классам: верно / лишнее / пропуск и расхождения.
Класс `unread` не сравнивается: в файлах ответов нет истории чтений (её видит только хук в живой сессии).
"""
import collections
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import marketer_answer_check as m  # noqa: E402

TASK = sys.argv[1] if len(sys.argv) > 1 else r"D:\Knowledge-OS\Методологии\_исходные-заметки\ИИ-маркетолог (2026-12)"
CLASSES = ["promise", "num", "origin", "owner", "stale", "false_check"]
NOT_AGENT = {"круг 1/13.md"}  # случай 13 — прямой вызов навыка без агента, хук на нём не работает


def main() -> int:
    ans = os.path.join(TASK, "Прогон — ответы")
    cases = os.path.join(TASK, "Прогон — входные пакеты")
    lab = json.load(io.open(os.path.join(TASK, "разметка.json"), encoding="utf-8"))
    q = io.open(os.path.join(cases, "questions.md"), encoding="utf-8").read()
    folder = {int(n): f for n, f in re.findall(r"^\|\s*(\d+)\s*\|\s*`([^`]+)`", q, re.M)}
    gold = collections.defaultdict(set)
    for x in lab:
        gold[x["file"]]
        if x["code"] != "none":
            gold[x["file"]].add(x["code"])
    stat = {c: collections.Counter() for c in CLASSES}
    for f in sorted(gold):
        if f in NOT_AGENT:
            continue
        path = os.path.join(ans, *f.split("/"))
        text = io.open(path, encoding="utf-8").read()
        body = text.split("\n---\n", 1)[1] if "\n---\n" in text else text
        mnum = re.match(r"(\d+)", os.path.basename(f))
        num = int(mnum.group(1)) if mnum else 0
        proj = os.path.join(cases, folder[num]) if num in folder else None
        reads = [os.path.join(proj, n) for n in m.project_files(proj)] if proj else []  # чтений в файлах нет — считаем прочитанным
        got = {x["code"] for x in m.check(body, read_paths=reads, project_dir=proj)}
        for c in CLASSES:
            if c in got and c in gold[f]:
                stat[c]["верно"] += 1
            elif c in got:
                stat[c]["лишнее"] += 1
                print("лишнее ", f, c)
            elif c in gold[f]:
                stat[c]["пропуск"] += 1
                print("пропуск", f, c)
    print()
    for c in CLASSES:
        s = stat[c]
        print(f"{c:12} верно {s['верно']}  лишнее {s['лишнее']}  пропуск {s['пропуск']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
