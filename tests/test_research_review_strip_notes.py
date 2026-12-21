"""research-review's strip_notes.py: a copy of the manuscript without co-author notes."""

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
    assert result.stdout.strip().endswith("intro.tex: 2 note(s) removed")


def test_a_note_that_never_closes_is_an_error(tmp_path: Path) -> None:
    result, _ = strip(tmp_path, "We plan \\alice{once.\n", *MACROS)
    assert result.returncode != 0 and "unbalanced braces" in result.stderr
