"""paper-float-compact/scripts/float_sizes.py: which neighbouring floats fit side by side, measured on the PDF.

The pages are drawn with pymupdf: paragraphs that set the text width, and tables stretched to it, the way a
full-width tabularx prints.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

pymupdf = pytest.importorskip("pymupdf")

SCRIPT = Path(__file__).resolve().parents[1] / "skills/paper-float-compact/scripts/float_sizes.py"
PROSE = "The paragraph around a float is set in the body size and fills"
LEFT, RIGHT = 54, 506


def prose(page, y, x=LEFT, lines=4, wide=True):
    for i in range(lines):
        page.insert_text((x, y + 12 * i), PROSE + (" " + PROSE if wide else ""), fontsize=8.5)
    return y + 12 * lines


def table(page, y, number, rows, x0=LEFT, x1=RIGHT):
    """A booktabs table whose columns are spread from x0 to x1, its first row the header."""
    page.insert_text((x0, y), f"Table {number}. " + "A caption as wide as its table. " * round((x1 - x0) / 120), fontsize=8)
    top = y + 12
    for ry in (top, top + 14, top + 14 * len(rows) + 4):
        page.draw_line((x0, ry), (x1, ry), width=0.6)
    for i, cells in enumerate(rows):
        for k, cell in enumerate(cells):
            page.insert_text((x0 + k * (x1 - x0) / len(cells), top + 10 + 14 * i), cell, fontsize=8)
    return top + 14 * len(rows) + 4


SMALL = [("Method", "Bench-A"), ("Ours", "71.4"), ("Baseline", "60.1")]
WIDE = [("Method", "Reads", "Writes", "Checks"), ("Ours", *["the picture and the task"] * 3)]
CITED = [("Method", "Bench-A"), ("Ours", "71.4"), ("A system with a long name (Johansson et al., 2026)", "60.1")]


def measure(tmp_path, draw, *args, aux=""):
    doc = pymupdf.open()
    draw(doc.new_page(width=612, height=792))
    doc.save(tmp_path / "main.pdf")
    (tmp_path / "main.aux").write_text(aux)
    r = subprocess.run([sys.executable, str(SCRIPT), str(tmp_path), *args], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout


def stacked(*tables):
    def draw(page):
        y = prose(page, 80)
        for number, rows in enumerate(tables, 1):
            y = table(page, y + 30, number, rows)
        prose(page, y + 40)
    return draw


def test_two_stretched_tables_that_need_half_a_row_fit(tmp_path):
    out = measure(tmp_path, stacked(SMALL, SMALL), aux="\\newlabel{tab:one}{{1}{1}}\n\\newlabel{sec:a}{{1}{1}}\n")
    line = next(ln for ln in out.splitlines() if ln.startswith("Table 1"))
    natural, printed = float(line.split("natural ")[1].split()[0]), float(line.split("printed ")[1].split()[0])
    assert "tab:one" in line and "sec:a" not in out
    assert natural < 100 and printed > 450, "stretching leaves the natural width as it was"
    assert "Table 1 + Table 2:" in out and "; FITS; stacked " in out


def test_a_wide_table_does_not_fit_beside_its_neighbour(tmp_path):
    out = measure(tmp_path, stacked(WIDE, WIDE))
    assert "Table 1 + Table 2:" in out and "pt even trimmed" in out and "FITS" not in out


def test_a_pair_that_fits_once_the_citation_leaves_the_row_name(tmp_path):
    out = measure(tmp_path, stacked(CITED, [("Method", *["the picture and the"] * 3), ("Ours", *["reads the picture"] * 3)]))
    first = next(ln for ln in out.splitlines() if ln.startswith("Table 1"))
    natural, trimmed = float(first.split("natural ")[1].split()[0]), float(first.split("trimmed ")[1].split(";")[0])
    assert natural - trimmed > 60, "(Johansson et al., 2026) at 8 pt"
    assert "FITS TRIMMED (" in out, out


def test_floats_already_side_by_side_are_no_pair(tmp_path):
    def draw(page):
        y = prose(page, 80)
        table(page, y + 30, 1, SMALL, x1=280)
        end = table(page, y + 30, 2, SMALL, x0=310)
        prose(page, end + 40)

    out = measure(tmp_path, draw)
    assert "beside Table 2" in out and "beside Table 1" in out and "Table 1 + Table 2" not in out, out


def test_a_full_width_float_that_fits_one_column_is_named(tmp_path):
    def draw(page):
        end = table(page, 80, 1, SMALL)
        for x in (LEFT, 300):
            prose(page, end + 40, x=x, lines=12, wide=False)

    out = measure(tmp_path, draw)
    assert "\\columnwidth" in out.splitlines()[0]
    assert "full width on a two-column page, though it fits \\columnwidth: Table 1 (" in out, out


def test_uv_can_install_what_the_script_imports():
    head = SCRIPT.read_text(encoding="utf-8").split("# ///\n")[0]
    assert head.startswith("# /// script\n") and '"pymupdf"' in head
