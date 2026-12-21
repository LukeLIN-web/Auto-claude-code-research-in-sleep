"""Tests for skills/neighbor-float-gaps/scripts/floats.py — the float list /neighbor-float-gaps counts from.

Every case is a LaTeX pattern met in the sources of published papers, where a float was missed, counted twice,
given a wrong caption or label, or put on the wrong side of the appendix.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "neighbor-float-gaps" / "scripts" / "floats.py"


def rows(tmp_path, body, **files):
    """(where, env, label, caption) of every float the script lists for `body`."""
    (tmp_path / "main.tex").write_text(body)
    for name, text in files.items():
        (tmp_path / f"{name}.tex").write_text(text)
    out = subprocess.run([sys.executable, str(SCRIPT), "--tsv", str(tmp_path / "main.tex")],
                         capture_output=True, text=True, check=True).stdout
    return [tuple(line.split("\t")[i] for i in (1, 2, 5, 6)) for line in out.splitlines()[1:]]


def test_two_captions_side_by_side_are_two_floats(tmp_path):
    body = r"""\begin{figure*}
\begin{minipage}{.5\linewidth}\includegraphics{a}\caption{Left {nested} one.}\label{fig:a}\end{minipage}
\begin{minipage}{.5\linewidth}\includegraphics{b}\caption[Short]{Right one.}\label{fig:b}\end{minipage}
\end{figure*}"""
    assert rows(tmp_path, body) == [("MAIN", "figure*", "fig:a", "Left {nested} one."),
                                    ("MAIN", "figure*", "fig:b", "Right one.")]


def test_subfigure_captions_stay_inside_their_figure(tmp_path):
    body = r"""\begin{figure}
\begin{subfigure}{.5\linewidth}\includegraphics{a}\caption{Panel}\label{fig:sub}\end{subfigure}
\caption{The whole figure.}\label{fig:whole}
\end{figure}"""
    assert rows(tmp_path, body) == [("MAIN", "figure", "fig:whole", "The whole figure.")]


def test_captionsetup_is_not_the_caption(tmp_path):
    body = r"\begin{table}\captionsetup{font=small}\caption{Scores.}\label{tab:s}\end{table}"
    assert rows(tmp_path, body) == [("MAIN", "table", "tab:s", "Scores.")]


def test_supplementary_title_starts_the_appendix(tmp_path):
    body = r"""\begin{figure}\caption{In the paper.}\end{figure}
\maketitlesupplementary
\begin{figure}\caption{In the supplement.}\end{figure}"""
    assert [r[0] for r in rows(tmp_path, body)] == ["MAIN", "APP"]


def test_teaserfigure_is_listed(tmp_path):
    body = r"\begin{teaserfigure}\includegraphics{t}\caption{Teaser.}\label{fig:teaser}\end{teaserfigure}"
    assert rows(tmp_path, body) == [("MAIN", "teaserfigure", "fig:teaser", "Teaser.")]


def test_commented_out_floats_are_not_listed(tmp_path):
    body = r"""% \begin{figure}\caption{Percent.}\end{figure}
\begin{comment}
\begin{figure}\caption{Comment environment.}\end{figure}
\end{comment}
\iffalse
\begin{table}\caption{Conditional.}\end{table}
\fi
\input{results}"""
    assert rows(tmp_path, body, results=r"\begin{table}\caption{Printed, 5\% higher.}\end{table}") == [
        ("MAIN", "table", "", r"Printed, 5\% higher.")]


def test_captionof_names_the_kind_inside_and_outside_a_float(tmp_path):
    body = r"""\begin{figure}
\begin{minipage}{.5\linewidth}\captionof{table}{A table in a figure.}\label{tab:in}\end{minipage}
\begin{minipage}{.5\linewidth}\caption{The figure.}\label{fig:in}\end{minipage}
\end{figure}
\begin{minipage}{\linewidth}\includegraphics{c}\captionof{figure}{Outside.}\label{fig:out}\end{minipage}"""
    assert rows(tmp_path, body) == [("MAIN", "table(captionof)", "tab:in", "A table in a figure."),
                                    ("MAIN", "figure", "fig:in", "The figure."),
                                    ("MAIN", "figure(captionof)", "fig:out", "Outside.")]
