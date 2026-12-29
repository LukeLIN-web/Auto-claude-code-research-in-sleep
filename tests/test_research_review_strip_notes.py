"""research-review's strip_notes.py: a copy of the manuscript without its authors' notes."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "research-review" / "scripts" / "strip_notes.py"
PREAMBLE = (
    "\\newcommand{\\alice}[1]{\\textcolor{red}{#1}}\n"
    "\\newcommand\\bob[1]{\\textcolor{blue}{#1}}\n"
    "\\NewDocumentCommand\\carol{m}{\\textcolor{green}{#1}}\n"
)
MACROS = ("--macros", "alice,bob,carol")


def strip(tmp_path: Path, body: str, *macros: str) -> tuple[subprocess.CompletedProcess[str], Path]:
    source = tmp_path / "paper"
    (source / "sec").mkdir(parents=True)
    (source / "main.tex").write_text(PREAMBLE, encoding="utf-8")
    (source / "sec" / "intro.tex").write_text(body, encoding="utf-8")
    (source / "figure.png").write_bytes(b"\x89PNG")
    out = tmp_path / "copy"
    result = subprocess.run([sys.executable, str(SCRIPT), str(source), str(out), *macros],
                            capture_output=True, text=True)
    assert (source / "sec" / "intro.tex").read_text(encoding="utf-8") == body
    return result, out


def test_notes_go_and_everything_else_stays(tmp_path: Path) -> None:
    body = (
        "We plan \\alice{say \\textbf{how} \\bob{agreed} \\} here}once.\n"
        "\\bob[inline]{two\n\nparagraphs}\n"
        "It is \\alicebold{fast}.\n"
    )
    result, out = strip(tmp_path, body, *MACROS)
    assert result.returncode == 0, result.stderr
    assert (out / "sec" / "intro.tex").read_text(encoding="utf-8") == "We plan once.\nIt is \\alicebold{fast}.\n"
    assert (out / "main.tex").read_text(encoding="utf-8") == PREAMBLE
    assert (out / "figure.png").is_file()
    assert result.stdout.strip().endswith("intro.tex: 0 comment line(s), 2 note(s) removed")


def test_comment_lines_go_except_where_they_are_printed(tmp_path: Path) -> None:
    printed = (
        "\\begin{lstlisting}[language=TeX]\n% printed\n\\end{lstlisting}\n"
        "\\begin{promptbox}{Title}\n  % printed too\n\\end{promptbox}\n"
    )
    body = (
        "% \\begin{verbatim}\nWe gain 5\\% here. % kept: not a whole line, \\begin{verbatim}\n"
        "  % TODO ask Bob\nA second line.\n" + printed + "%last"
    )
    source = tmp_path / "paper"
    source.mkdir()
    (source / "style.sty").write_text("\\lstnewenvironment{promptbox}[1]{}{}\n", encoding="utf-8")
    (source / "main.tex").write_text(body, encoding="utf-8")
    result = subprocess.run([sys.executable, str(SCRIPT), str(source), str(tmp_path / "copy")],
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert (tmp_path / "copy" / "main.tex").read_text(encoding="utf-8") == (
        "We gain 5\\% here. % kept: not a whole line, \\begin{verbatim}\nA second line.\n" + printed
    )
    assert result.stdout.strip().endswith("main.tex: 3 comment line(s), 0 note(s) removed")


def test_a_note_that_never_closes_is_an_error(tmp_path: Path) -> None:
    result, _ = strip(tmp_path, "We plan \\alice{once.\n", *MACROS)
    assert result.returncode != 0 and "unbalanced braces" in result.stderr
