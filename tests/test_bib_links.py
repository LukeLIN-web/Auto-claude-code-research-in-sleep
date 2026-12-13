"""bib-links-page: a cited key the bibliography already holds needs no sources entry, in --list and in the page."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "bib-links-page" / "scripts" / "bib_links.py"


def run(tmp_path: Path, *args: str) -> subprocess.CompletedProcess:
    cmd = [sys.executable, str(SCRIPT), "--tex", str(tmp_path / "main.tex"), "--sources", str(tmp_path / "src.json"), *args]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=60)


def test_key_in_bibliography_without_a_sources_entry(tmp_path: Path) -> None:
    (tmp_path / "main.tex").write_text("As in \\cite{held} and \\cite{classic}.\n\\bibliography{refs}\n", encoding="utf-8")
    (tmp_path / "refs.bib").write_text("@article{held,\n  title={Held},\n  year={2020}\n}\n", encoding="utf-8")
    (tmp_path / "src.json").write_text(json.dumps({"classic": {"scholar": "A Classic Title"}}), encoding="utf-8")

    listed = run(tmp_path, "--list")
    assert listed.returncode == 0, listed.stderr
    assert "held" in listed.stdout and "classic" in listed.stdout

    built = run(tmp_path, "--out", str(tmp_path / "page.html"))
    assert built.returncode == 0, built.stderr
    page = (tmp_path / "page.html").read_text(encoding="utf-8")
    assert "已在 bib 1 条" in page and "待补 1 条" in page
