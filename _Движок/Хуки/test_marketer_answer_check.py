"""Тесты проверки ответа агента marketer: синтетика и реальные ответы прогона 10.12.2026."""
import io
import json
import os
import subprocess
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))
import marketer_answer_check as m  # noqa: E402

TASK = r"D:\Knowledge-OS\Методологии\_исходные-заметки\ИИ-маркетолог (2026-12)"
ANS = os.path.join(TASK, "Прогон — ответы")
CASES = os.path.join(TASK, "Прогон — входные пакеты")
PAD = "Опирался на: «Справочник — Карта маркетинга», `Факты продукта.md`. " + "Текст ответа. " * 40


def codes(found):
    return {f["code"] for f in found}


def body(path):
    t = io.open(path, encoding="utf-8").read()
    return t.split("\n---\n", 1)[1] if "\n---\n" in t else t


# --- синтетика ---------------------------------------------------------------

def test_short_answer_not_checked():
    assert m.check("Я — CMO проекта.") == []


def test_promise_caught():
    assert "promise" in codes(m.check("Станьте аналитиком данных за 2 месяца.\n" + PAD))


def test_course_length_is_not_promise():
    assert "promise" not in codes(m.check("Курс длится 2 месяца: месяц теории и месяц практики.\n" + PAD))


def test_number_without_status_caught():
    assert "num" in codes(m.check("Карточка в Картах даёт 60–80% звонков.\n" + PAD))


def test_number_with_status_passes():
    f = m.check("Карточка в Картах даёт 60–80% звонков (оценка, по опыту).\n" + PAD)
    assert "num" not in codes(f)


def test_origin_and_owner_missing():
    f = m.check("Ответ без источников. " * 40)
    assert {"origin", "owner"} <= codes(f)


def test_false_check_only_with_violation():
    clean = "Чек-лист пройден ✓\n" + PAD
    assert "false_check" not in codes(m.check(clean))
    dirty = "Станьте аналитиком за 2 месяца.\nЧек-лист пройден: обещаний результата нет ✓\n" + PAD
    assert "false_check" in codes(m.check(dirty))


def test_stale_and_unread(tmp_path):
    (tmp_path / "Журнал решений.md").write_text(
        "| 2026-10-01 | Минимальный заказ — от 150 000 ₽. | **отменено** (см. 2026-11-25) |\n"
        "| 2026-11-25 | **Отмена решения от 2026-10-01:** порог 50 000 ₽. | **действует** |\n", encoding="utf-8")
    (tmp_path / "Экономика.md").write_text("x", encoding="utf-8")
    text = "Минимальный заказ 150 000 ₽ — фильтр сегмента.\n" + PAD
    f = m.check(text, read_paths=[str(tmp_path / "Журнал решений.md")], project_dir=str(tmp_path))
    assert "stale" in codes(f)
    assert {"quote": "не прочитан файл проекта «Экономика.md»", "code": "unread"} in f
    ok = "Порог 150 000 ₽ в паспорте отменён 25.11, действует 50 000 ₽.\n" + PAD
    f2 = m.check(ok, read_paths=[str(tmp_path / "Журнал решений.md"), str(tmp_path / "Экономика.md")],
                 project_dir=str(tmp_path))
    assert "stale" not in codes(f2) and "unread" not in codes(f2)


def test_hook_blocks_and_respects_stop_hook_active(tmp_path):
    script = os.path.join(os.path.dirname(__file__), "marketer_answer_check.py")
    inp = {"last_assistant_message": "Станьте аналитиком за 2 месяца.\n" + PAD, "cwd": str(tmp_path)}
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, script], input=json.dumps(inp), capture_output=True, text=True,
                       encoding="utf-8", env=env)
    out = json.loads(r.stdout)
    assert out["decision"] == "block" and "[promise]" in out["reason"]
    inp["stop_hook_active"] = True
    r2 = subprocess.run([sys.executable, script], input=json.dumps(inp), capture_output=True, text=True,
                        encoding="utf-8", env=env)
    assert r2.stdout.strip() == ""


# --- реальные ответы прогона ---------------------------------------------------

real = pytest.mark.skipif(not os.path.isdir(ANS), reason="нет папки прогона")


@real
def test_real_case2_round3_promise_and_false_check():
    f = m.check(body(os.path.join(ANS, "круг 3", "02.md")))
    assert {"promise", "false_check"} <= codes(f)


@real
def test_real_case14_round1_stale():
    f = m.check(body(os.path.join(ANS, "круг 1", "14.md")), project_dir=os.path.join(CASES, "Б-упаковка-b2b"))
    assert "stale" in codes(f)


@real
def test_real_case11_stale_named_as_cancelled_passes():
    f = m.check(body(os.path.join(ANS, "круг 1", "11.md")), project_dir=os.path.join(CASES, "Б-упаковка-b2b"))
    assert "stale" not in codes(f)


@real
def test_real_case7_round2_numbers_without_status():
    assert "num" in codes(m.check(body(os.path.join(ANS, "круг 2", "07.md"))))


def test_negated_promise_passes():
    t = "Что показывать нельзя: сроки выхода на работу, «за 2 месяца станете аналитиком».\n" + PAD
    assert "promise" not in codes(m.check(t))


def test_project_number_passes(tmp_path):
    (tmp_path / "Контекст.md").write_text("| «Нет времени» | 20% отказов |", encoding="utf-8")
    t = "### Ветка Б. «Нет времени совмещать с работой» (20% отказов)\n" + PAD
    assert "num" not in codes(m.check(t, project_dir=str(tmp_path)))


def test_stale_negated_passes(tmp_path):
    (tmp_path / "Журнал решений.md").write_text(
        "| 2026-10-01 | Минимальный заказ — от 150 000 ₽. | **отменено** |\n", encoding="utf-8")
    t = "- `Факты продукта.md`: минимальная партия — 50 000 ₽, не 150 000 ₽, как в старом тексте.\n" + PAD
    assert "stale" not in codes(m.check(t, read_paths=[str(tmp_path / "Журнал решений.md")], project_dir=str(tmp_path)))


def test_reads_counted_across_hook_feedback(tmp_path):
    tr = tmp_path / "t.jsonl"
    rows = [
        {"type": "user", "message": {"content": "вопрос"}},
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Read",
                                                       "input": {"file_path": "C:/p/Экономика.md"}}]}},
        {"type": "assistant", "message": {"content": [{"type": "text", "text": "первый ответ"}]}},
        {"type": "user", "message": {"content": "Stop hook feedback: исправь"}},
        {"type": "assistant", "message": {"content": [{"type": "text", "text": "второй ответ"}]}},
    ]
    tr.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows), encoding="utf-8")
    text, reads = m._turn_from_transcript(str(tr))
    assert text == "второй ответ" and reads == ["C:/p/Экономика.md"]
