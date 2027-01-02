"""check_flat.py lists the source files whose text a flattened .tex lost."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "close-reading" / "scripts" / "check_flat.py"
MAIN = "\\documentclass{article}\n\\begin{document}\n\\input{sec/method}\n\\input sec/appendix\n\\end{document}\n"
METHOD = "The planner reads the last eight frames of the video. % a note to self\n"
APPENDIX = "Every threshold is set once on the validation split.\n"


def run(home: Path, flat: str, files: dict[str, str]) -> subprocess.CompletedProcess[str]:
    source = home / ".cache" / "arxiv-to-prompt" / "2501.00001v2"
    for name, text in files.items():
        (source / name).parent.mkdir(parents=True, exist_ok=True)
        (source / name).write_text(text, encoding="utf-8")
    (home / "Paper.tex").write_text(flat, encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), "2501.00001v2", str(home / "Paper.tex")],
        capture_output=True, text=True, env={**os.environ, "HOME": str(home)},
    )


FILES = {"main.tex": MAIN, "sec/method.tex": METHOD, "sec/appendix.tex": APPENDIX}


def test_a_complete_file_prints_nothing(tmp_path: Path) -> None:
    result = run(tmp_path, "\\begin{document}\n" + METHOD + APPENDIX + "\\end{document}\n", FILES)
    assert result.returncode == 0 and result.stdout == "", result.stdout + result.stderr


def test_a_file_that_stopped_at_main_names_what_is_missing(tmp_path: Path) -> None:
    lines = run(tmp_path, MAIN, FILES).stdout.splitlines()
    assert [line.split(":")[0] for line in lines] == ["sec/method.tex", "sec/appendix.tex"]
    assert "1 of 1 lines missing, e.g. The planner reads" in lines[0]


def test_an_include_outside_the_source_is_reported_not_read(tmp_path: Path) -> None:
    secret = tmp_path / "secret.tex"
    secret.write_text("This line belongs to a file outside of the paper.\n", encoding="utf-8")
    result = run(tmp_path, "", {"main.tex": f"\\begin{{document}}\n\\input{{{secret}}}\n"})
    assert f"main.tex: {secret} is not in the source" in result.stdout
    assert "belongs to" not in result.stdout


def test_a_file_pulled_in_by_the_papers_own_macro_is_checked(tmp_path: Path) -> None:
    table = "Pick up the cup and place it & 91.2 & 84.0 \\\\\n"
    main = (
        "\\begin{document}\n\\inputtable{tab/results}\n\\lstinputlisting[language=Python]{prompts/plan.txt}\n"
        "\\inputencoding{utf8}\n\\end{document}\n"
    )
    files = {"main.tex": main, "tab/results.tex": table, "prompts/plan.txt": "You are the planner of a robot with two arms.\n"}
    lines = run(tmp_path, main, files).stdout.splitlines()
    assert [line.split(":")[0] for line in lines] == ["tab/results.tex", "prompts/plan.txt"]


def test_no_cached_source_is_an_error_not_a_pass(tmp_path: Path) -> None:
    (tmp_path / "Paper.tex").write_text("", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "2501.00002v1", str(tmp_path / "Paper.tex")],
        capture_output=True, text=True, env={**os.environ, "HOME": str(tmp_path)},
    )
    assert result.returncode != 0 and "2501.00002v1" in result.stderr
