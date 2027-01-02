"""changed_sentences.py: which sentences of a draft go to the reviewers, and where each one is said to be."""
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/paper-claim-audit/scripts/changed_sentences.py"

MAIN = r"""\documentclass{article}
\begin{document}
\input{sec/intro}
% \input{sec/dropped}
\include{sec/results.tex}
\end{document}
"""
INTRO = r"""We beat the baseline by 4.2 points, e.g. on
three benchmarks. It costs 5\% less. % Nobody reads this remark.
The judge reads the log.
% A commented-out line sits inside this paragraph.
Then it decides
"""
RESULTS = r"""\begin{table}
\caption{Accuracy on both samples. Bold marks the best.}
\begin{tabular}{lr}
Ours & 85.3 \\
Baseline & 81.1 \\
\end{tabular}
\end{table}
"""


def draft(root, intro=INTRO, results=RESULTS):
    (root / "sec").mkdir(parents=True)
    (root / "main.tex").write_text(MAIN, encoding="utf-8")
    (root / "sec/intro.tex").write_text(intro, encoding="utf-8")
    (root / "sec/results.tex").write_text(results, encoding="utf-8")
    (root / "sec/dropped.tex").write_text("This section is not in the paper.\n", encoding="utf-8")
    (root / "template.tex").write_text("The template of the venue says hello.\n", encoding="utf-8")
    return root


def cut(*args):
    r = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True)
    return r.returncode, [tuple(line.split("\t")) for line in r.stdout.splitlines()], r.stderr


def test_whole_draft_is_what_the_paper_reads(tmp_path):
    rc, rows, _ = cut(draft(tmp_path / "new"))
    assert rc == 0
    got = dict((s, loc) for loc, s in rows)
    assert got["We beat the baseline by 4.2 points, e.g. on three benchmarks."] == "sec/intro.tex:1"
    assert got[r"It costs 5\% less."] == "sec/intro.tex:2"
    assert got["The judge reads the log."] == "sec/intro.tex:3"
    assert got["Then it decides"] == "sec/intro.tex:5"
    assert got["Baseline & 81.1"] == "sec/results.tex:5"
    text = " ".join(got)
    for absent in ("Nobody reads", "commented-out", "not in the paper", "template"):
        assert absent not in text


def test_since_keeps_only_sentences_that_changed(tmp_path):
    old = draft(tmp_path / "old")
    # one number changes; another sentence only moves and is wrapped differently
    intro = INTRO.replace("The judge reads the log.\n", "").replace("5\\%", "6\\%")
    new = draft(tmp_path / "new", intro, "The judge\nreads the log.\n\n" + RESULTS)
    rc, rows, err = cut(new, "--since", old)
    assert rc == 0
    assert rows == [("sec/intro.tex:2", r"It costs 6\% less.")]
    assert "# sec/intro.tex: 1 of 3 sentences" in err


def test_a_missing_file_is_named(tmp_path):
    new = draft(tmp_path / "new")
    (new / "sec/results.tex").unlink()
    rc, _, err = cut(new)
    assert rc == 0 and "not found, not cut" in err and "results.tex" in err
    rc, rows, err = cut(new, "--main", "paper.tex")
    assert rc != 0 and not rows and "--main" in err
