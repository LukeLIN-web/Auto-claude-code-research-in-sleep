"""paper-readiness-page's check_page.py: a broken page fails with each problem named, a clean page passes, and --base
lists what the older version already had on one line; --floats and --shot show the page's parts."""

from __future__ import annotations

import os
import pwd
import struct
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "paper-readiness-page" / "scripts" / "check_page.py"

BROKEN = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>:root{color-scheme:light dark}</style></head>
<body><main><p>Prose.</p><div style="width:2000px">wide</div>
<section id="t1"><table style="width:300px"><thead><tr><th>A header far too long to fit on one line here</th><th>B<br>two</th></tr></thead>
<tbody><tr><td>row</td><td>1.0</td></tr></tbody></table></section>
<svg viewBox="0 0 100 20"><text x="0" y="10" style="fill:var(--undefined)">label</text></svg>
<script>let x = ;</script></main></body></html>
"""

CLEAN = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>:root{color-scheme:light dark} svg text{fill:CanvasText}</style></head>
<body><main><p>Prose. Higher by 1.5 points (p = 0.27).</p><table><thead><tr><th>A</th><th>B<br>two</th><th data-setting>Limit (seconds)</th></tr></thead>
<tbody><tr><td>row, top-p = 0.95</td><td>1.0</td><td>600</td></tr></tbody></table>
<svg viewBox="0 0 100 20"><text x="0" y="10">label</text></svg><script>let x = 1;</script></main></body></html>
"""

# What a page may not print, and a prose column that leaves the screen's sides empty.
CONTENT = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>:root{color-scheme:light dark} main{max-width:900px}</style></head>
<body><main><p>Prose.</p><figure id="t2"><span class="kicker">Table 2</span>
<table><thead><tr><th>System</th><th>Cost ($)</th><th>每局用时（秒）</th><th>p-value</th></tr></thead>
<tbody><tr><td>ours</td><td>0.10</td><td>12</td><td>0.03</td></tr><tr><td>control, <i>p</i> &lt; 0.001</td><td>0.2</td><td>14</td><td>–</td></tr></tbody></table>
<figcaption><b>Ours is higher.</b> Exact test, p = 1.3×10⁻⁵.</figcaption></figure></main></body></html>
"""


def browser() -> str:
    """the suite runs under a throwaway $HOME (conftest.py), so look in the real one"""
    real_home = pwd.getpwuid(os.getuid()).pw_dir
    sys.path.insert(0, str(SCRIPT.parent))
    try:
        import check_page

        with pytest.MonkeyPatch.context() as mp:
            mp.setenv("HOME", real_home)
            return check_page.browser()
    except SystemExit:
        pytest.skip("no headless Chrome on this machine")
    finally:
        sys.path.pop(0)


def run(page: Path, *args: str) -> subprocess.CompletedProcess:
    env = {**os.environ, "CHROME": browser()}
    return subprocess.run([sys.executable, str(SCRIPT), *args, str(page)], capture_output=True, text=True, timeout=600, env=env)


def test_broken_page_reports_each_problem(tmp_path: Path) -> None:
    page = tmp_path / "broken.html"
    page.write_text(BROKEN, encoding="utf-8")
    r = run(page)
    assert r.returncode == 1
    out = r.stdout
    assert "SyntaxError" in out and "line 6" in out
    assert "past the viewport" in out
    assert "header or row-label cells wrap (A header far too long" in out
    assert "SVG text painted black" in out and "1440px dark" in out
    assert out.rstrip().splitlines()[-1].startswith("FAIL:")


def test_clean_page_passes(tmp_path: Path) -> None:
    page = tmp_path / "clean.html"
    page.write_text(CLEAN, encoding="utf-8")
    r = run(page)
    assert r.returncode == 0, r.stdout
    assert r.stdout.rstrip().splitlines()[-1] == "OK"


def test_p_values_cost_columns_and_a_narrow_column_are_reported(tmp_path: Path) -> None:
    page = tmp_path / "content.html"
    page.write_text(CONTENT, encoding="utf-8")
    r = run(page)
    assert r.returncode == 1
    lines = r.stdout.splitlines()
    (p_value,) = [line for line in lines if "p value: #t2 Table 2" in line]
    assert "3 in cells or captions" in p_value  # the header, the cell with a nested tag, the caption
    (cost,) = [line for line in lines if "cost or time column: #t2 Table 2" in line]
    assert "2 headers" in cost and "Cost ($) | 每局用时（秒）" in cost
    assert any("prose column: under 1500px: 900px" in line for line in lines)
    assert lines[-1] == "FAIL: 3 problems"


def test_a_long_heading_and_a_card_split_into_short_bullets_are_reported(tmp_path: Path) -> None:
    page = tmp_path / "long.html"
    card = '<section id="c"><div class="card"><h3>One</h3><ul>' + "<li>a bullet of thirty characters.</li>" * 10 + "</ul></div></section>"
    page.write_text(CLEAN.replace("<main>", "<main><h1>" + "h" * 81 + "</h1>" + card), encoding="utf-8")
    r = run(page)
    assert r.returncode == 1
    assert "(h1 81 of 80)" in r.stdout and "text too long: #c One" in r.stdout and "(card 303 of 300)" in r.stdout
    assert r.stdout.splitlines()[-1] == "FAIL: 2 problems"


def test_notes_and_caption_of_a_figure_are_counted_together_without_its_table(tmp_path: Path) -> None:
    page = tmp_path / "notes.html"
    row = "<tr><td>" + "cell " * 20 + "</td></tr>"
    figure = '<figure id="f"><p>' + "a" * 90 + "</p><p>NOTE</p><table><tbody>" + row * 3 + "</tbody></table></figure>"
    for extra, code in ((110, 0), (111, 1)):
        page.write_text(CLEAN.replace("<main>", "<main>" + figure.replace("NOTE", "b" * extra)), encoding="utf-8")
        r = run(page)
        assert r.returncode == code, r.stdout
    assert "(figure 201 of 200)" in r.stdout


def test_a_closed_details_in_a_float_is_not_counted(tmp_path: Path) -> None:
    page = tmp_path / "details.html"
    for state, code in (("", 0), (" open", 1)):
        figure = f'<figure id="f"><p>Ours.</p><details{state}><summary>An example</summary><p>{"a" * 200}</p></details></figure>'
        page.write_text(CLEAN.replace("<main>", "<main>" + figure), encoding="utf-8")
        r = run(page)
        assert r.returncode == code, r.stdout


def test_a_float_that_is_no_figure_is_counted_without_its_html_drawing(tmp_path: Path) -> None:
    page = tmp_path / "float.html"
    drawing = '<div role="img" aria-label="bars"><span>' + "label " * 40 + "</span></div>"
    for length, code in ((200, 0), (201, 1)):
        body = f'<div class="float" id="f">{drawing}<p>{"a" * length}</p></div>'
        page.write_text(CLEAN.replace("<main>", "<main>" + body), encoding="utf-8")
        r = run(page)
        assert r.returncode == code, r.stdout
    assert "(div 201 of 200)" in r.stdout


def test_a_caption_that_names_a_panel_by_its_position_is_reported(tmp_path: Path) -> None:
    page = tmp_path / "panels.html"
    for caption, named in (("左图是用时，右图是调用数。The Left Panel shows time.", 3),
                           ("用时那张是中位数。右边两列没测，以上图注同表 2。The left column counts calls.", 0)):
        figure = f'<p>左图在正文里。</p><figure id="f"><figcaption><b>Ours is faster.</b> {caption}</figcaption></figure>'
        page.write_text(CLEAN.replace("<main>", "<main>" + figure), encoding="utf-8")
        r = run(page)
        assert r.returncode == bool(named), r.stdout
        assert ("panel named by position: #f " in r.stdout and f"{named} in captions" in r.stdout) == bool(named), r.stdout


def test_a_long_title_in_a_row_that_opens_with_a_cite_key_is_not_counted(tmp_path: Path) -> None:
    page = tmp_path / "links.html"
    for key, code in (('<code class="key">li2026long</code>', 0), ("<code>li2026long</code>", 1)):
        row = f"<table><tbody><tr><td>{key}</td><td>{'title ' * 21}</td></tr></tbody></table>"
        page.write_text(CLEAN.replace("<main>", "<main>" + row), encoding="utf-8")
        r = run(page)
        assert r.returncode == code, r.stdout


def test_base_reports_only_what_the_edit_added(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TMPDIR", str(tmp_path))
    git = ["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@example.com"]
    page = tmp_path / "page.html"
    page.write_text(CONTENT, encoding="utf-8")
    subprocess.run([*git, "init", "-q"], check=True)
    subprocess.run([*git, "add", "page.html"], check=True)
    subprocess.run([*git, "commit", "-q", "-m", "first"], check=True)

    page.write_text(CONTENT.replace("Table 2", "Table 3"), encoding="utf-8")  # renumbered: the same table by its id
    r = run(page, "--base", "HEAD")
    assert r.returncode == 0, r.stdout
    assert r.stdout.splitlines()[-2:] == [
        f"{page}: 3 problems already in HEAD: p value (#t2), cost or time column (#t2), prose column (under 1500px: 900px)", "OK"]

    page.write_text(CONTENT.replace("<td>0.10</td>", "<td>0.10 (p = 0.04)</td>"), encoding="utf-8")
    r = run(page, "--base", "HEAD")
    assert r.returncode == 1
    assert "1 in cells or captions" in r.stdout and "p = 0.04" in r.stdout and "0.001" not in r.stdout
    assert "cost or time column: " not in r.stdout
    assert r.stdout.splitlines()[-1] == "FAIL: 1 new problems"

    fresh = tmp_path / "fresh.html"  # not in that commit yet: every problem is new
    fresh.write_text(CONTENT, encoding="utf-8")
    assert run(fresh, "--base", "HEAD").stdout.splitlines()[-1] == "FAIL: 3 new problems"
    assert "has no commit nosuch" in run(page, "--base", "nosuch").stderr

    r = run(page, "--base", "HEAD", "--shot", "t2")  # the pictures, then the check
    assert r.returncode == 1
    assert Path(r.stdout.splitlines()[0]).name == "t2-desktop.png" and r.stdout.splitlines()[-1] == "FAIL: 1 new problems"


def test_floats_lists_headings_cards_and_floats_with_their_lines_and_lengths(tmp_path: Path) -> None:
    page = tmp_path / "outline.html"
    page.write_text("""<!DOCTYPE html><html><head><meta charset="utf-8"></head><body><!-- <figure id="old"> -->
<h1>The verdict</h1><section id="cards"><div class="card win"><h3>One</h3><p>body</p></div>
<div class="card"><h3>Two</h3><p>
""" + "a" * 298 + """</p></div></section>
<figure id="t1"><span class="kicker">Table 1</span><table><tr><td>not counted<br></td></tr></table>
<figcaption>Ours.</figcaption>
</figure><script>document.body.insertAdjacentHTML("beforeend", "<h2>Late</h2>")</script></body></html>""", encoding="utf-8")
    r = run(page, "--floats")
    assert r.returncode == 0, r.stderr
    assert r.stdout.splitlines() == [
        "2-2  h1  11 of 80  The verdict",
        "2-2  card  7 of 300  One",
        "3-4  card  302 of 300 OVER  Two",
        "5-7  figure#t1  13 of 200  Table 1",
        "built by a script  h2  4 of 80  Late",
    ]


def test_shot_saves_the_element_at_three_settings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TMPDIR", str(tmp_path))
    page = tmp_path / "shot.html"
    page.write_text("""<!DOCTYPE html><html><head><style>body{margin:0}</style></head><body><div style="height:3000px"></div>
<figure id="f" style="margin:0;height:100px;background:#f00"></figure><div style="height:3000px"></div></body></html>""", encoding="utf-8")
    r = run(page, "--shot", "f")
    pictures = [Path(line) for line in r.stdout.splitlines()]
    assert [p.name for p in pictures] == ["f-desktop.png", "f-phone.png", "f-dark.png"]
    sizes = [struct.unpack(">II", p.read_bytes()[16:24]) for p in pictures]  # twice the CSS pixels, 12px above and below
    assert sizes == [(2880, 248), (780, 248), (2880, 248)]
    blank = tmp_path / "blank.html"  # the element is in the picture, not an empty strip of the page
    blank.write_text(page.read_text(encoding="utf-8").replace("#f00", "#fff"), encoding="utf-8")
    assert Path(run(blank, "--shot", "f").stdout.splitlines()[0]).read_bytes() != pictures[0].read_bytes()
    assert "no element with id nosuch" in run(page, "--shot", "nosuch").stderr
