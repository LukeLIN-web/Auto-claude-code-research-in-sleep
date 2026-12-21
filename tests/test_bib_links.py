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


def test_stale_entries_and_suggested_misc_are_printed_and_rows_follow_the_key(tmp_path: Path) -> None:
    (tmp_path / "refs.bib").write_text("@article{held,\n  title={Held}\n}\n", encoding="utf-8")
    misc = {"url": "https://example.com/tool", "title": "Tool", "bibtex": "@misc{tool, title={Tool}}"}
    sources = {"withdrawn": {"scholar": "Withdrawn"}, "tool": misc, "held": {"scholar": "Held"}, "Classic": {"scholar": "Classic"}}
    (tmp_path / "src.json").write_text(json.dumps(sources), encoding="utf-8")

    pages = []
    for cites in ("tool,Classic,held", "held,Classic,tool"):
        (tmp_path / "main.tex").write_text(f"\\cite{{{cites}}}\n\\bibliography{{refs}}\n", encoding="utf-8")
        listed = run(tmp_path, "--list")
        assert listed.returncode == 0, listed.stderr
        lines = listed.stdout.splitlines()
        assert [line.split()[0] for line in lines[:-1]] == ["Classic", "held", "tool"]
        assert lines[-1] == "STALE (delete from the sources file): withdrawn, held"
        built = run(tmp_path, "--out", str(tmp_path / "page.html"))
        summary = "2 to add, 0 to rename, 1 already in the .bib; 1 to add with a suggested @misc: tool"
        assert built.stdout.splitlines()[-1].endswith(summary)
        pages.append((tmp_path / "page.html").read_text(encoding="utf-8"))
    assert pages[0] == pages[1]


def test_a_paper_held_under_another_key_is_a_rename(tmp_path: Path, monkeypatch, capsys) -> None:
    monkeypatch.syspath_prepend(str(SCRIPT.parent))
    import bib_links

    monkeypatch.setattr(bib_links, "arxiv_meta", lambda ids: {i: ("A Paper", 3) for i in ids})
    (tmp_path / "main.tex").write_text("\\cite{ours}\n\\bibliography{refs}\n", encoding="utf-8")
    (tmp_path / "refs.bib").write_text("@article{theirs,\n  eprint={2601.00001}\n}\n", encoding="utf-8")
    (tmp_path / "src.json").write_text(json.dumps({"ours": "2601.00001"}), encoding="utf-8")
    page = tmp_path / "page.html"
    monkeypatch.setattr(sys, "argv", ["x", "--tex", str(tmp_path / "main.tex"), "--sources", str(tmp_path / "src.json"),
                                      "--list", "--out", str(page)])
    bib_links.main()
    out = capsys.readouterr().out
    assert "bib 里叫 theirs" in out and "0 to add, 1 to rename, 0 already in the .bib" in out and "STALE" not in out
    text = page.read_text(encoding="utf-8")
    assert "待补 0 条" in text and "改名 1 条" in text and "key 叫 theirs，改成 ours" in text
