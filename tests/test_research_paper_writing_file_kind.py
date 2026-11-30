"""check_draft.py scores a .tex file as an introduction only when it is one."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "research-paper-writing" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import style_metrics as sm  # noqa: E402

PROSE = (
    "Our planner beats the baseline on every task. It is fast. It is small. "
    "We train it once and it runs on one card without any change to the policy.\n"
)


def write(tmp_path: Path, name: str, text: str) -> Path:
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def test_kind_by_section_and_by_name(tmp_path: Path) -> None:
    assert sm.file_kind(write(tmp_path, "a.tex", "\\begin{abstract}x\\end{abstract}")) == "abstract"
    assert sm.file_kind(write(tmp_path, "s.tex", "\\section{Introduction}\n" + PROSE)) == "intro"
    assert sm.file_kind(write(tmp_path, "1_intro.tex", PROSE)) == "intro"
    assert sm.file_kind(write(tmp_path, "4_experiments.tex", "\\section{Experiments}\n" + PROSE)) == "body"
    caption = "\\begin{table}\\caption{" + PROSE + "}\\end{table}\n"
    assert sm.file_kind(write(tmp_path, "ablation.tex", caption)) == "body"
    assert sm.sections(tmp_path / "ablation.tex") == {}


def test_a_table_file_gets_no_introduction_warning(tmp_path: Path) -> None:
    rows = ("\\begin{tabular}{lrrr}\nA & \\begin{tabular}[b]{c}B\\\\C\\end{tabular} & D & E \\\\\n"
            "Ours & 51.9 & 44.9 & 23.9 \\\\\nBase & 42.4 & 34.6 & 20.3 \\\\\n\\end{tabular}\n")
    table = write(tmp_path, "ablation.tex", "\\begin{table}\\caption{" + PROSE + "}\n" + rows + "\\end{table}\n")
    intro = write(tmp_path, "1_intro.tex", PROSE)

    def run(path: Path) -> str:
        return subprocess.run([sys.executable, str(SCRIPTS / "check_draft.py"), str(path)],
                              capture_output=True, text=True).stdout

    assert "introduction:" not in run(table)
    assert "numbers in one sentence" not in run(table)
    assert "introduction:" in run(intro)
