"""bib-links-page: what the list and the page show for each cited key, and the \\cite keys --recite rewrites."""

from __future__ import annotations

import io
import json
import subprocess
import sys
import urllib.error
from pathlib import Path

import pytest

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
        summary = "2 to add, 1 already in the .bib, 0 to recite; 1 to add with a suggested @misc: tool"
        assert built.stdout.splitlines()[-1].endswith(summary)
        pages.append((tmp_path / "page.html").read_text(encoding="utf-8"))
    assert pages[0] == pages[1]


PASTED = """@misc{zhang2026benchcadcomprehensive,
      title={BenchCAD: A Comprehensive Benchmark},
      eprint={2605.10806},
      archivePrefix={arXiv}
}
@software{authors2024cadquery, title = "{CadQuery}, a parametric {CAD} library", year = {2024}}
@article{first2020twice, title={Pasted Twice}}
@article{second2020twice,
  title={Pasted twice},
}
@inproceedings{other2021same, title={Same Title}, journal={arXiv preprint arXiv:2101.00002}}
@book{held, title={Held}}
"""
SOURCES = {
    "benchcad": "2605.10806",
    "cadquery": {"url": "https://example.com/cadquery", "title": "CadQuery, a Parametric CAD Library"},
    "twice": {"scholar": "Pasted Twice"},
    "same": "2101.00001",
    "absent": {"scholar": "Nobody Pasted This"},
}
TITLES = {"2605.10806": ("BenchCAD: renamed in its second version", 12), "2101.00001": ("Same Title", 2)}


@pytest.fixture
def paper(tmp_path: Path, monkeypatch, capsys):
    """a draft whose references were pasted under their own names, and a call of the script on it"""
    monkeypatch.syspath_prepend(str(SCRIPT.parent))
    import bib_links

    monkeypatch.setattr(bib_links, "arxiv_meta", lambda ids: {i: TITLES[i] for i in ids})
    (tmp_path / "sec").mkdir()
    (tmp_path / "main.tex").write_bytes(
        b"% \\cite{benchcad} in a comment\r\nAs \\citet{benchcad} and \\citep[see][Table~2]{held, benchcad,cadquery} do.\r\n"
        b"\\input{sec/a}\n\\bibliography{refs}\n")
    (tmp_path / "sec" / "a.tex").write_text("\\cite{twice,same}, \\citep*{absent} and \\cite{cadquery}; benchcad.\n", encoding="utf-8")
    (tmp_path / "unread.tex").write_text("\\cite{benchcad}\n", encoding="utf-8")
    (tmp_path / "refs.bib").write_text(PASTED, encoding="utf-8")
    (tmp_path / "src.json").write_text(json.dumps(SOURCES), encoding="utf-8")

    def call(*args: str) -> str:
        monkeypatch.setattr(sys, "argv", ["x", "--tex", str(tmp_path / "main.tex"), "--sources", str(tmp_path / "src.json"), *args])
        bib_links.main()
        return capsys.readouterr().out

    return call


def snapshot(root: Path) -> dict[str, bytes]:
    return {str(p.relative_to(root)): p.read_bytes() for p in root.rglob("*") if p.suffix in (".tex", ".bib")}


def test_recite_matches_by_arxiv_id_then_title_and_only_prints(tmp_path: Path, paper) -> None:
    before = snapshot(tmp_path)
    out = paper("--recite")
    assert "RECITE: benchcad -> zhang2026benchcadcomprehensive\n" in out  # the arXiv id, though the titles differ
    assert "RECITE: cadquery -> authors2024cadquery\n" in out  # no arXiv id: the title, case and braces aside
    assert "RECITE: twice -> several entries, left alone: first2020twice, second2020twice\n" in out
    assert "RECITE: same" not in out  # same title, but the entry is another arXiv paper
    assert "2 to recite; no entry for: absent, same; entries nothing cites: other2021same" in out
    assert snapshot(tmp_path) == before


def test_recite_apply_rewrites_only_the_cite_keys_the_paper_reads(tmp_path: Path, paper) -> None:
    before = snapshot(tmp_path)
    assert "rewrote main.tex, sec/a.tex" in paper("--recite", "--apply")
    after = snapshot(tmp_path)
    new = b"zhang2026benchcadcomprehensive"
    assert after["main.tex"] == (b"% \\cite{" + new + b"} in a comment\r\nAs \\citet{" + new + b"} and \\citep[see][Table~2]{held, "
                                 + new + b",authors2024cadquery} do.\r\n\\input{sec/a}\n\\bibliography{refs}\n")
    assert after["sec/a.tex"] == b"\\cite{twice,same}, \\citep*{absent} and \\cite{authors2024cadquery}; benchcad.\n"
    assert after["refs.bib"] == before["refs.bib"] and after["unread.tex"] == before["unread.tex"]
    assert "STALE (delete from the sources file): benchcad, cadquery" in paper("--list")
    assert "rewrote nothing" in paper("--recite", "--apply")


def test_two_keys_of_one_paper_become_one(tmp_path: Path, paper) -> None:
    (tmp_path / "src.json").write_text(json.dumps({**SOURCES, "bench": "2605.10806"}), encoding="utf-8")
    (tmp_path / "sec" / "a.tex").write_text("\\cite{benchcad, held,bench}\n", encoding="utf-8")
    paper("--recite", "--apply")
    assert (tmp_path / "sec" / "a.tex").read_text(encoding="utf-8") == "\\cite{zhang2026benchcadcomprehensive,held}\n"


def test_a_paper_the_bibliography_holds_is_not_on_the_page(tmp_path: Path, paper) -> None:
    out = paper("--out", str(tmp_path / "page.html"))
    assert "2 to add, 1 already in the .bib, 3 to recite" in out and "RECITE: benchcad -> " in out
    page = (tmp_path / "page.html").read_text(encoding="utf-8")
    assert "待补 2 条" in page and "已在 bib 1 条" in page and "改名" not in page
    assert "benchcad" not in page and "条目名不用改" in page and "先核对第一条的标题" in page


def test_a_long_title_is_cut_at_a_word_and_kept_whole_in_the_tooltip(tmp_path: Path, paper) -> None:
    title = "Learning " + "to Compose Executable Stacks " * 5 + "End"
    (tmp_path / "src.json").write_text(json.dumps({**SOURCES, "absent": {"scholar": title}}), encoding="utf-8")
    paper("--out", str(tmp_path / "page.html"))
    page = (tmp_path / "page.html").read_text(encoding="utf-8")
    shown = page.split(f'<span title="{title}">')[1].split("</span>")[0]
    assert shown.endswith("…") and len(shown) <= 101 and title.startswith(shown[:-1]) and title[len(shown) - 1] == " "


def test_arxiv_rate_limits_are_waited_out_three_times(monkeypatch) -> None:
    monkeypatch.syspath_prepend(str(SCRIPT.parent))
    import bib_links

    feed = (b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>http://arxiv.org/abs/2601.00001v2</id>'
            b"<title>A\n  Paper</title><author/><author/></entry></feed>")
    answers, waits = [], []

    def urlopen(url, timeout):
        code = answers.pop(0)
        if code != 200:
            raise urllib.error.HTTPError(url, code, "", {}, None)
        return io.BytesIO(feed)

    monkeypatch.setattr(bib_links.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(bib_links.time, "sleep", waits.append)
    answers[:] = [429, 503, 200]
    assert bib_links.arxiv_meta(["2601.00001"]) == {"2601.00001": ("A Paper", 2)} and waits == [20, 60]
    for codes, slept in (([429] * 4, [20, 60, 120]), ([404], [])):
        answers[:], waits[:] = codes, []
        with pytest.raises(urllib.error.HTTPError):
            bib_links.arxiv_meta(["2601.00001"])
        assert waits == slept and not answers
