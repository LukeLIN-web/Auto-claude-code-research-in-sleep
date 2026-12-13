"""paper-readiness-page's check_page.py: a broken page fails with each problem named, a clean page passes."""

from __future__ import annotations

import os
import pwd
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
<body><main><p>Prose.</p><table><thead><tr><th>A</th><th>B<br>two</th></tr></thead><tbody><tr><td>row</td><td>1.0</td></tr></tbody></table>
<svg viewBox="0 0 100 20"><text x="0" y="10">label</text></svg><script>let x = 1;</script></main></body></html>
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


def run(page: Path) -> subprocess.CompletedProcess:
    env = {**os.environ, "CHROME": browser()}
    return subprocess.run([sys.executable, str(SCRIPT), str(page)], capture_output=True, text=True, timeout=600, env=env)


def test_broken_page_reports_each_problem(tmp_path: Path) -> None:
    page = tmp_path / "broken.html"
    page.write_text(BROKEN, encoding="utf-8")
    r = run(page)
    assert r.returncode == 1
    out = r.stdout
    assert "SyntaxError" in out and "(line 6)" in out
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
