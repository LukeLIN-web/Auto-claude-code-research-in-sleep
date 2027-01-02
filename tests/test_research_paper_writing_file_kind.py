"""check_draft.py scores a .tex file as an introduction only when it is one."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "research-paper-writing" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import style_metrics as sm  # noqa: E402
from check_draft import split_paper  # noqa: E402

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


def test_a_one_file_paper_is_split_into_its_checked_parts(tmp_path: Path) -> None:
    lines = [
        "\\documentclass{article}", "\\begin{document}",
        "\\begin{abstract}", "It delves into planning.", "\\end{abstract}",
        "% \\section{Introduction} an old draft", "\\section{Introduction}", "A pivotal step.",
        "\\section{Method}", "This is pivotal too.",
        "\\section{Experiments}", "We score 1.5, 2.5, 3.5 and 4.5 on four tasks.",
        "\\bibliography{refs}", "\\appendix", "\\section{More results}", "A pivotal appendix.", "\\end{document}", ""]
    paper = write(tmp_path, "main.tex", "\n".join(lines))
    (tmp_path / "parts").mkdir()

    parts = dict(split_paper(str(paper), tmp_path / "parts"))
    kept = {label: [n for n, line in enumerate(Path(part).read_text().splitlines()) if line and line == lines[n]]
            for label, part in parts.items()}
    assert kept == {f"{paper} [abstract]": [2, 3, 4], f"{paper} [Introduction]": [6, 7], f"{paper} [Experiments]": [10, 11]}

    out = subprocess.run([sys.executable, str(SCRIPTS / "check_draft.py"), "--abstract", str(paper)],
                         capture_output=True, text=True).stdout
    assert [line[3:] for line in out.splitlines() if line.startswith("==")] == list(kept)
    assert out.count("LLM tell") == 2 and "numbers in one sentence" in out


def test_a_section_file_is_checked_whole(tmp_path: Path) -> None:
    intro = str(write(tmp_path, "1_intro.tex", PROSE))
    assert split_paper(intro, tmp_path) == [(intro, intro)]


def test_a_p_value_in_the_main_text_warns(tmp_path: Path) -> None:
    short = "Our agent succeeds more often, though the gain is not significant ($p=0.0528$).\n"
    defined = "We call a difference significant when a paired permutation test gives $p<0.05$.\n"
    plain = "Our agent succeeds more often, though the gain is not significant. We sample with top-p 0.95.\n"
    for name, text, warned in (("4_experiments.tex", short, 1), ("4_experiments.tex", defined, 0), ("4_experiments.tex", plain, 0),
                               ("X_appendix.tex", short, 0), ("extra.tex", "\\appendix\n" + short, 0)):
        draft = write(tmp_path, name, "\\section{Experiments}\n" + text)
        out = subprocess.run([sys.executable, str(SCRIPTS / "check_draft.py"), str(draft)], capture_output=True, text=True).stdout
        assert out.count("p value in the main text") == warned, (name, text, out)
