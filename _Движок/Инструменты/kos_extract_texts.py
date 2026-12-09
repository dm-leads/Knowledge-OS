"""Извлечение текста из документов обучающих курсов для чтения агентами.

PDF, docx, pptx, xlsx, html и zip-архивы с ними → .txt с той же структурой папок в отдельной папке.
Исходники не меняются. Повторный запуск пропускает уже извлечённое (--force — заново).

    python kos_extract_texts.py <папка курса> <папка вывода> [--force]

Итог печатается строкой: документов, извлечено, пустых (скан без текста), не поддержано.
Пустые и неподдержанные перечисляются в <вывод>/_извлечение.txt — их читатель отмечает в реестре.
"""
import argparse
import os
import re
import sys
import tempfile
import zipfile

DOC_EXT = {".pdf", ".docx", ".pptx", ".xlsx", ".xls", ".htm", ".html"}
SKIP_EXT = {".ttf", ".woff", ".woff2", ".eot", ".txt", ".md", ".jpg", ".jpeg", ".png", ".webp", ".svg", ".gif", ".css", ".js", ".mp4", ".mp3"}


def pdf_text(path):
    import fitz
    with fitz.open(path) as doc:
        return "\n".join(f"--- стр. {i + 1} ---\n{page.get_text()}" for i, page in enumerate(doc))


def docx_text(path):
    import docx
    d = docx.Document(path)
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for row in t.rows:
            parts.append(" | ".join(c.text.strip() for c in row.cells))
    return "\n".join(parts)


def pptx_text(path):
    from pptx import Presentation
    out = []
    for i, slide in enumerate(Presentation(path).slides, 1):
        out.append(f"--- слайд {i} ---")
        for shape in slide.shapes:
            if shape.has_text_frame:
                out.append(shape.text_frame.text)
            if getattr(shape, "has_table", False) and shape.has_table:
                for row in shape.table.rows:
                    out.append(" | ".join(c.text for c in row.cells))
        if slide.has_notes_slide:
            out.append("[заметки] " + slide.notes_slide.notes_text_frame.text)
    return "\n".join(out)


def xlsx_text(path):
    import openpyxl
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    out = []
    for ws in wb.worksheets:
        out.append(f"--- лист {ws.title} ---")
        for row in ws.iter_rows(values_only=True):
            if any(v is not None for v in row):
                out.append(" | ".join("" if v is None else str(v) for v in row))
    return "\n".join(out)


def xls_text(path):
    import xlrd
    book = xlrd.open_workbook(path)
    out = []
    for sh in book.sheets():
        out.append(f"--- лист {sh.name} ---")
        for r in range(sh.nrows):
            row = [str(v) for v in sh.row_values(r)]
            if any(row):
                out.append(" | ".join(row))
    return "\n".join(out)


def html_text(path):
    raw = open(path, encoding="utf-8", errors="replace").read()
    raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
    raw = re.sub(r"(?s)<[^>]+>", " ", raw)
    return re.sub(r"[ \t]+", " ", raw)


READERS = {".pdf": pdf_text, ".docx": docx_text, ".pptx": pptx_text, ".xlsx": xlsx_text, ".xls": xls_text,
           ".htm": html_text, ".html": html_text}


def process_tree(src, dst, force, stats, issues, prefix=""):
    for dp, _, files in os.walk(src):
        for name in files:
            path = os.path.join(dp, name)
            rel = os.path.join(prefix, os.path.relpath(path, src))
            ext = os.path.splitext(name)[1].lower()
            if ext == ".zip":
                with tempfile.TemporaryDirectory() as tmp:
                    try:
                        with zipfile.ZipFile(path) as z:
                            z.extractall(tmp)
                    except (zipfile.BadZipFile, OSError) as exc:
                        issues.append(f"не распакован: {rel} ({exc})")
                        continue
                    process_tree(tmp, dst, force, stats, issues, prefix=rel + "_распаковано")
                continue
            if ext in SKIP_EXT:
                continue
            if ext not in DOC_EXT:
                stats["unsupported"] += 1
                issues.append(f"не поддержан: {rel}")
                continue
            stats["docs"] += 1
            out = os.path.join(dst, rel + ".txt")
            if os.path.exists(out) and not force:
                stats["done"] += 1
                continue
            try:
                text = READERS[ext](path)
            except Exception as exc:  # битый файл не должен ронять весь курс
                issues.append(f"ошибка: {rel} ({type(exc).__name__}: {exc})")
                continue
            os.makedirs(os.path.dirname(out), exist_ok=True)
            with open(out, "w", encoding="utf-8") as fh:
                fh.write(text)
            stats["done"] += 1
            if len(re.sub(r"\s|--- (стр|слайд|лист)[^\n]*---", "", text)) < 50:
                stats["empty"] += 1
                issues.append(f"пустой (скан?): {rel}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    stats = {"docs": 0, "done": 0, "empty": 0, "unsupported": 0}
    issues = []
    os.makedirs(a.dst, exist_ok=True)
    process_tree(a.src, a.dst, a.force, stats, issues)
    with open(os.path.join(a.dst, "_извлечение.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(issues) + "\n")
    print(f"документов {stats['docs']}, извлечено {stats['done']}, пустых {stats['empty']}, "
          f"не поддержано {stats['unsupported']}")
    return 0 if stats["done"] == stats["docs"] else 1


if __name__ == "__main__":
    sys.exit(main())
