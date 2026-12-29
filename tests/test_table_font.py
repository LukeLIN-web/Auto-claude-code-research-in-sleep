"""Tests for skills/paper-table-craft/scripts/check_table_font.py — the printed
type-size gate for tables (floor 7.5 pt) behind /paper-table-craft step 5, and
for the figures `--figure` names (/paper-figure-craft, Measuring the printed size).

The PDFs are drawn with pymupdf: a caption block, booktabs-like horizontal
rules sharing their ends, and cell text at known sizes.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

pymupdf = pytest.importorskip("pymupdf")

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "skills" / "paper-table-craft" / "scripts" / "check_table_font.py"


def table(page, top, caption, size, rows=("Method 71.4 58.2", "Baseline 60.1 55.0"), x0=72, x1=300):
    """A caption above three rules, with one header and `rows` set at `size` pt."""
    page.insert_text((x0, top), caption, fontsize=9)
    y = top + 14
    for ry in (y, y + 14, y + 14 + 14 * len(rows) + 4):
        page.draw_line((x0, ry), (x1, ry), width=0.6)
    page.insert_text((x0 + 4, y + 10), "System Bench-A Bench-B", fontsize=size)
    for i, row in enumerate(rows):
        page.insert_text((x0 + 4, y + 26 + 14 * i), row, fontsize=size)
    return y + 14 + 14 * len(rows) + 4


def run(pdf, *args):
    return subprocess.run([sys.executable, str(SCRIPT), str(pdf), *args],
                          capture_output=True, text=True, check=False)


@pytest.fixture
def paper(tmp_path):
    doc = pymupdf.open()
    page = doc.new_page(width=612, height=792)
    bottom = table(page, 80, "Table 1. Ours leads on both benchmarks.", 8)
    # a raised superscript after a cell: excluded as a script
    page.insert_text((150, bottom - 8), "2", fontsize=5.5)
    page.insert_text((72, bottom + 40), "Body prose that cites Table 2 in passing.", fontsize=10)
    table(page, bottom + 90, "Table 2. A table set too small.", 6)
    pdf = tmp_path / "main.pdf"
    doc.save(pdf)
    (tmp_path / "main.aux").write_text(
        "\\newlabel{tab:main}{{1}{1}{Ours leads}{table.caption.1}{}}\n"
        "\\newlabel{tab:small}{{2}{1}{A table}{table.caption.2}{}}\n"
    )
    return pdf


def test_every_table_measured_and_small_one_flagged(paper):
    r = run(paper)
    assert r.returncode == 1, r.stdout
    lines = r.stdout.splitlines()
    assert lines[0].startswith("Table 1") and "body  8.0 pt  min  8.0 pt" in lines[0]
    assert lines[0].endswith("8.0 pt"), "the 5.5 pt superscript must not set the minimum"
    assert lines[1].startswith("Table 2") and "UNDER 7.5 pt" in lines[1]
    assert lines[2].startswith("body sizes differ")
    assert lines[3].startswith("FAIL: 2 of 2 tables measured")


def test_select_by_label_through_aux(paper):
    r = run(paper, "--table", "tab:main")
    assert r.returncode == 0, r.stdout
    table1 = next(l for l in run(paper).stdout.splitlines() if l.startswith("Table 1"))
    assert r.stdout.splitlines() == [table1, "OK: 1 tables, body 8.0 pt"]


def test_select_by_printed_number_and_floor(paper):
    assert run(paper, "--table", "2").returncode == 1
    assert run(paper, "--table", "2", "--floor", "5.5").returncode == 0


def test_missing_table_and_unknown_label_fail(paper):
    r = run(paper, "--table", "7")
    assert r.returncode == 1 and "Table 7: caption not found" in r.stdout
    r = run(paper, "--table", "tab:nope")
    assert r.returncode == 1 and "no such \\label" in (r.stdout + r.stderr)


def test_table_without_rules_is_not_measured(tmp_path):
    doc = pymupdf.open()
    page = doc.new_page(width=612, height=792)
    page.insert_text((72, 80), "Table 1. No rules at all.", fontsize=9)
    page.insert_text((76, 100), "System Bench-A", fontsize=8)
    pdf = tmp_path / "bare.pdf"
    doc.save(pdf)
    r = run(pdf)
    assert r.returncode == 1 and "not measured" in r.stdout


def test_caption_split_into_blocks_reaches_its_rules(tmp_path):
    """A bold takeaway and a legend the PDF stores as two text blocks are one
    caption: the rules sit close under the legend, far under the first line."""
    doc = pymupdf.open()
    page = doc.new_page(width=612, height=792)
    page.insert_text((72, 80), "Table 1. Ours leads on both benchmarks.", fontsize=9, fontname="hebo")
    for i, text in enumerate(("Legend: columns are success rates over three seeds;",
                              "the last row is ours, the closed block is not ranked;",
                              "a dash marks a benchmark the method does not report;",
                              "times are seconds per episode on one card.")):
        page.insert_text((72, 94 + 10 * i), text, fontsize=8)
    table(page, 122, "", 8)
    pdf = tmp_path / "split.pdf"
    doc.save(pdf)
    blocks = [b for b in page.get_text("dict")["blocks"] if b["bbox"][1] < 130]
    assert len(blocks) == 2, "fixture must store the caption as two blocks"
    r = run(pdf)
    assert r.returncode == 0, r.stdout
    assert r.stdout.splitlines()[0].startswith("Table 1") and "body  8.0 pt" in r.stdout


PROSE = "The paragraph around a float is set in the body size and fills"


def prose(page, x, y, lines=4):
    for i in range(lines):
        page.insert_text((x, y + 12 * i), PROSE, fontsize=8.5)
    return y + 12 * lines


def drawing(page, x, y, size, label="Bench-A"):
    """A 200 x 60 pt frame with one label inside it and one tick label under it."""
    page.draw_rect((x, y, x + 200, y + 60), width=0.6)
    page.insert_text((x + 20, y + 30), label, fontsize=size)
    page.insert_text((x + 20, y + 72), "0.5", fontsize=size)
    return y + 76


@pytest.fixture
def two_columns(tmp_path):
    """Left: a table set small, then Figure 1 (8 pt). Right: Figure 2 with a 6 pt label under a paragraph."""
    doc = pymupdf.open()
    page = doc.new_page(width=612, height=792)
    bottom = table(page, 80, "Table 1. A table above the figure.", 6, x0=54, x1=290)
    end = drawing(page, 60, bottom + 30, 8)
    page.insert_text((180, end - 40), "2", fontsize=5)            # a raised superscript of the next label
    page.insert_text((170, end - 36), "ms", fontsize=8)
    page.insert_text((54, end + 14), "Figure 1. Ours is faster on every benchmark, in the left column.", fontsize=8)
    prose(page, 54, end + 50)
    y = prose(page, 320, 80)
    end = drawing(page, 330, y + 20, 8)
    page.insert_text((440, end - 20), "tiny label", fontsize=6)
    page.insert_text((320, end + 14), "Figure 2. The other column holds a figure with a small label.", fontsize=8)
    prose(page, 320, end + 50)
    pdf = tmp_path / "main.pdf"
    doc.save(pdf)
    (tmp_path / "main.aux").write_text("\\newlabel{fig:speed}{{1}{1}{Ours}{figure.caption.1}{}}\n")
    return pdf


def test_figure_type_is_read_above_its_caption_only(two_columns):
    r = run(two_columns, "--figure", "1")
    assert r.returncode == 0, r.stdout
    lines = r.stdout.splitlines()
    assert lines[0].startswith("Figure 1") and "min  8.0 pt" in lines[0] and "max  8.0 pt" in lines[0], (
        "neither the 6 pt table above, the 5 pt superscript, the other column nor the paragraph is the figure's")
    assert lines[1:] == ["OK: 1 figures, type 8.0 to 8.0 pt"], "with --figure alone no table is measured"
    assert run(two_columns, "--figure", "fig:speed").stdout == r.stdout


def test_figure_under_the_floor_fails(two_columns):
    r = run(two_columns, "--figure", "1", "--figure", "2")
    assert r.returncode == 1
    lines = r.stdout.splitlines()
    assert "min  6.0 pt 'tiny label'" in lines[1] and lines[1].endswith("UNDER 7.5 pt")
    assert lines[2].startswith("why so small:"), "the causes are printed where the failure is read"
    assert lines[-1].startswith("FAIL: 2 of 2 figures measured")
    assert run(two_columns, "--figure", "2", "--floor", "6").returncode == 0


def test_table_and_figure_share_one_verdict_line(two_columns):
    r = run(two_columns, "--table", "1", "--figure", "1")
    assert r.returncode == 1, "the 6 pt table fails the run though the figure passes"
    assert r.stdout.splitlines()[-1].startswith("FAIL: 1 of 1 tables measured, 1 figures, type 8.0 to 8.0 pt")


def test_missing_and_unreadable_figures_fail(tmp_path, two_columns):
    r = run(two_columns, "--figure", "9")
    assert r.returncode == 1 and "Figure 9: caption not found" in r.stdout
    assert "why so small" not in r.stdout
    doc = pymupdf.open()
    page = doc.new_page(width=612, height=792)
    page.draw_rect((72, 80, 300, 160), width=0.6)
    page.insert_text((72, 180), "Figure 1. A drawing whose labels are outlines.", fontsize=9)
    pdf = tmp_path / "outlines.pdf"
    doc.save(pdf)
    r = run(pdf, "--figure", "1")
    assert r.returncode == 1 and "not measured: no text above its caption" in r.stdout


def test_first_page_title_is_not_the_teasers_type(tmp_path):
    doc = pymupdf.open()
    page = doc.new_page(width=612, height=792)
    page.insert_text((72, 80), "A Title Set Large", fontsize=14)
    end = drawing(page, 180, 110, 8)
    page.insert_text((72, end + 14), "Figure 1. " + "A teaser under the title spans the page. " * 2, fontsize=8)
    prose(page, 72, end + 50, lines=10)
    pdf = tmp_path / "teaser.pdf"
    doc.save(pdf)
    r = run(pdf, "--figure", "1")
    assert r.returncode == 0 and "max  8.0 pt" in r.stdout, r.stdout


def test_figures_measures_every_figure_and_passes_one_without_readable_type(tmp_path, two_columns):
    r = run(two_columns, "--figures")
    lines = r.stdout.splitlines()
    assert r.returncode == 1 and [line[:8] for line in lines[:2]] == ["Figure 1", "Figure 2"], r.stdout
    assert lines[1].endswith("UNDER 7.5 pt") and "Table" not in r.stdout
    doc = pymupdf.open()
    page = doc.new_page(width=612, height=792)
    end = drawing(page, 72, 80, 8)
    page.insert_text((72, end + 14), "Figure 1. A drawing with labels.", fontsize=9)
    page = doc.new_page(width=612, height=792)
    page.draw_rect((72, 80, 300, 160), width=0.6)
    page.insert_text((72, 180), "Figure 2. A render without any label.", fontsize=9)
    pdf = tmp_path / "render.pdf"
    doc.save(pdf)
    r = run(pdf, "--figures")
    assert r.returncode == 0 and "Figure 2    p.2   not measured" in r.stdout, r.stdout
    assert r.stdout.splitlines()[-1] == "OK: 1 of 2 figures measured, type 8.0 to 8.0 pt"


def test_a_two_column_page_among_one_column_ones_has_its_own_line_width(tmp_path):
    doc = pymupdf.open()
    for _ in range(3):
        page = doc.new_page(width=612, height=792)
        for i in range(50):
            page.insert_text((54, 80 + 12 * i), PROSE + " " + PROSE, fontsize=8.5)
    page = doc.new_page(width=612, height=792)
    end = drawing(page, 60, prose(page, 54, 80) + 20, 8)
    page.insert_text((54, end + 14), "Figure 1. A drawing under a paragraph.", fontsize=8)
    prose(page, 54, end + 50)
    prose(page, 320, 80, lines=20)
    pdf = tmp_path / "mixed.pdf"
    doc.save(pdf)
    r = run(pdf, "--figures")
    assert r.returncode == 0 and "max  8.0 pt" in r.stdout, r.stdout


def test_uv_can_install_what_the_script_imports():
    head = SCRIPT.read_text(encoding="utf-8").split("# ///\n")[0]
    assert head.startswith("# /// script\n") and '"pymupdf"' in head
