"""Лимиты Codex CLI (подписка ChatGPT) из последней записи журнала сессий.

Печатает долю израсходованного в окне 5 часов и в недельном окне и время сброса.
Код выхода: 0 — можно запускать; 2 — порог превышен, новый запуск не начинать.

    python kos_codex_limits.py [--max-5h 80] [--max-week 85]
"""
import argparse
import datetime as dt
import glob
import json
import os
import sys


def latest_limits():
    files = sorted(glob.glob(os.path.expanduser("~/.codex/sessions/*/*/*/*.jsonl")), key=os.path.getmtime)
    for path in reversed(files):
        found = None
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if '"rate_limits"' not in line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                stack = [obj]
                while stack:
                    cur = stack.pop()
                    if isinstance(cur, dict):
                        if isinstance(cur.get("rate_limits"), dict) and cur["rate_limits"].get("primary"):
                            found = cur["rate_limits"]
                        stack.extend(cur.values())
                    elif isinstance(cur, list):
                        stack.extend(cur)
        if found:
            return path, found
    return None, None


def fmt(window):
    reset = dt.datetime.fromtimestamp(window["resets_at"]).strftime("%d.%m %H:%M")
    return f"{window['used_percent']:.0f} % (сброс {reset})"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-5h", type=float, default=80)
    ap.add_argument("--max-week", type=float, default=85)
    args = ap.parse_args()
    path, lim = latest_limits()
    if not lim:
        print("лимиты не найдены в ~/.codex/sessions — запустите codex хотя бы раз")
        return 1
    p, s = dict(lim["primary"]), dict(lim.get("secondary") or {})
    now = dt.datetime.now().timestamp()
    for window in (p, s):  # запись старше сброса окна: окно уже обнулилось
        if window and window.get("resets_at", now + 1) <= now:
            window["used_percent"] = 0.0
            window["resets_at"] = now
    age = dt.datetime.now() - dt.datetime.fromtimestamp(os.path.getmtime(path))
    print(f"5 часов: {fmt(p)}; неделя: {fmt(s) if s else 'нет данных'}; запись {int(age.total_seconds() // 60)} мин назад")
    over = p["used_percent"] >= args.max_5h or (s and s["used_percent"] >= args.max_week)
    print("СТОП: порог превышен, новый запуск не начинать" if over else "можно запускать")
    return 2 if over else 0


if __name__ == "__main__":
    sys.exit(main())
