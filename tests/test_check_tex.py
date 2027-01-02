"""paper-compile/scripts/check_tex.py: what fails a paper's source, and what only warns."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/paper-compile/scripts/check_tex.py"


def run(tmp_path, body, *args, aux=""):
    (tmp_path / "main.tex").write_text(body, encoding="utf-8")
    (tmp_path / "main.aux").write_text(aux, encoding="utf-8")
    r = subprocess.run([sys.executable, SCRIPT, tmp_path / "main.tex", *args], capture_output=True, text=True)
    assert r.returncode in (0, 1), r.stderr
    lines = r.stdout.splitlines()
    warnings = [line for line in lines if line.startswith("WARN ")]
    hits = [line for line in lines[:-1] if line not in warnings]
    assert r.returncode == bool(hits)
    return hits, warnings


@pytest.mark.parametrize("name", ["3DBench", "3D shapes", "2D", "Model-2B", "Model 4.5", "Bench3", "GPT-5.5"])
def test_digits_of_a_name_are_not_a_number_in_the_takeaway(tmp_path, name):
    assert run(tmp_path, rf"\caption{{\textbf{{Our loop wins on {name}.}} Legend with 12 tasks.}}") == ([], [])


@pytest.mark.parametrize("number", ["12", "53.9", "10K", "7B", "1,000", "5x"])
def test_a_number_in_the_takeaway_fails(tmp_path, number):
    hits, _ = run(tmp_path, rf"\caption{{\textbf{{Our loop wins by {number} tasks.}} Legend.}}")
    assert len(hits) == 1 and "bold takeaway" in hits[0]


@pytest.mark.parametrize("length, hits, warnings", [(600, 0, 0), (601, 0, 1), (700, 0, 1), (701, 1, 0)])
def test_a_long_caption_warns_and_a_very_long_one_fails(tmp_path, length, hits, warnings):
    found = run(tmp_path, r"\caption{" + "a" * length + "}")
    assert [len(lines) for lines in found] == [hits, warnings]
    assert all(f"caption is {length} chars" in line for lines in found for line in lines)


def test_leak_adds_to_the_built_in_pattern(tmp_path):
    body = "text on myhost7\n% numbers from outputs/run1\n"
    assert len(run(tmp_path, body)[0]) == 1
    hits, _ = run(tmp_path, body, "--leak", "myhost[0-9]")
    assert [h.split(":")[1] for h in hits] == ["1", "2"]


def test_a_script_named_without_its_directory_only_warns(tmp_path):
    hits, warnings = run(tmp_path, "The model writes \\texttt{solve.py} for each task.\n% made by build_table.py\n")
    assert hits == [] and len(warnings) == 1
    assert "main.tex:1 (solve.py)" in warnings[0] and "main.tex:2 (build_table.py)" in warnings[0]


@pytest.mark.parametrize("line", ["see docs/results.md", "% from outputs/run1", "% eval_res of the last run",
                                  "/home/someone/paper", "/shared/data",  # privacy-ok
                                  "% scripts/build_table.py", "% made by ../plot.py"])
def test_a_path_in_the_repo_still_fails(tmp_path, line):
    hits, warnings = run(tmp_path, line)
    assert len(hits) == 1 and "repo-internal path" in hits[0] and warnings == []


FILL = r"\begin{tabular*}{\textwidth}{@{\extracolsep{\fill}}lcc@{}}"


@pytest.mark.parametrize("definition, row", [
    ("", r"\rowcolor{gray!10}Ours & 1 & 2 \\"),
    (r"\newcommand{\ours}[1]{\rowcolor{gray!10}#1}", r"\ours{Ours} & 1 & 2 \\"),
    (r"\def\ours{\rowcolor{gray!10}}", r"\ours Ours & 1 & 2 \\"),
])
def test_stretched_columns_with_a_tinted_row_fail(tmp_path, definition, row):
    table = r"\begin{table*}\label{tab:a}" + FILL + row + r"\end{tabular*}\end{table*}"
    hits, _ = run(tmp_path, definition + "\n" + table)
    assert len(hits) == 1 and "tab:a" in hits[0] and "rowcolor" in hits[0]
    assert run(tmp_path, definition + "\n" + table.replace(r"\extracolsep{\fill}", ""))[0] == []
    assert run(tmp_path, definition + "\n" + table.replace(row, r"Ours & 1 & 2 \\"))[0] == []


def header(*rows):
    return (r"\begin{table}\label{tab:h}\begin{tabular}{lcc}\toprule " + " ".join(rows)
            + r"\midrule A & 1 & 2 \\ \bottomrule\end{tabular}\end{table}")


@pytest.mark.parametrize("rows, cells", [
    ([r"Method & Cost (\$) $\downarrow$ & Time (s) $\downarrow$ \\"], 0),
    ([r"Method & Cost $\downarrow$ & Time (s) $\downarrow$ \\"], 1),
    ([r" & \multicolumn{2}{c}{Success (\%)} \\ \cmidrule(lr){2-3}", r"Method & seen $\uparrow$ & new $\uparrow$ \\"], 0),
    ([r" & \multicolumn{2}{c}{Success} \\ \cmidrule(lr){2-3}", r"Method & seen $\uparrow$ & new $\uparrow$ \\"], 2),
    ([r"Method & \shortstack{Med.\\CD $\downarrow$} & Time (s) \\", r" & $\times 10^3$ & \\"], 0),
])
def test_a_header_arrow_without_a_unit_warns(tmp_path, rows, cells):
    hits, warnings = run(tmp_path, header(*rows))
    assert hits == []
    assert sum(w.count("arrow}") + w.count("arrow$") for w in warnings) == cells


@pytest.mark.parametrize("columns, warned", [
    (r"{tabular}{@{}>{\raggedright\arraybackslash}p{62pt}cc@{}}", True),
    (r"{tabular*}{\textwidth}{p{62pt}cc}", True),
    (r"{tabular}{@{}lp{62pt}c@{}}", False),
])
def test_a_result_table_whose_label_column_wraps_warns(tmp_path, columns, warned):
    table = (r"\begin{table}\label{tab:w}\begin" + columns + r"\toprule Method & \textbf{A} & B \\ \midrule Ours & CELL & 4 \\"
             r"\bottomrule\end{tabular}\end{table}")
    hits, warnings = run(tmp_path, table.replace("CELL", r"\textbf{65.0}"))
    assert hits == [] and len(warnings) == warned and all("tab:w: the label column" in w for w in warnings)
    assert run(tmp_path, table.replace("CELL", "text")) == ([], [])  # a table of settings may wrap


def scores(head, *rows):
    return (r"\begin{table}\label{tab:s}\begin{tabular}{lccc}\toprule " + head + r"\midrule " + " ".join(rows)
            + r"\bottomrule\end{tabular}\end{table}")


PLAIN = r"Method & A & B & C \\"


@pytest.mark.parametrize("table, named", [
    (scores(PLAIN, r"X & 64.5 & 0.51 & 3 \\", r"Ours & 65.0 & \cellcolor{c!10}\textbf{0.62} & 4 \\"), ["B"]),
    (scores(PLAIN, r"X & 64.5 & 51.0 & 3 \\", r"Ours & 65.0 & 62.0 & 4 \\"), []),
    # a unit, a value over 1 in the column, or a one-decimal percentage under 1
    (scores(r"Method & A & CD ($\times 10^3$) & C \\", r"X & 64.5 & 0.17 & 3 \\"), []),
    (scores(r"Method & A & CD & C \\", r"X & 64.5 & 45.91 & 3 \\", r"Ours & 65.0 & 0.17 & 4 \\"), []),
    (scores(PLAIN, r"X & 64.5 & 0.4 & 3 \\", r"Ours & 65.0 & -- & 4 \\"), []),
    # benchmarks as rows: no column is all on 0-1, the row is
    (scores(PLAIN, r"Bench-A & 64.5 & 60.0 & 61.0 \\", r"Bench-B & \underline{0.645} & \textbf{0.646} & 0.628 \\"), ["Bench-B"]),
    (scores(PLAIN, r"Bench-A & 64.5 & 60.0 & 61.0 \\", r"Bench-B (\%) & 0.64 & 0.65 & 0.62 \\"), []),
])
def test_a_table_on_a_0_to_1_scale_warns(tmp_path, table, named):
    hits, warnings = run(tmp_path, table)
    assert hits == [] and len(warnings) == bool(named)
    assert [w.split("kept on 0-1: ")[1] for w in warnings] == named


@pytest.mark.parametrize("text, numbers", [
    ("It reaches 0.645, above 0.640.", 2),
    (r"It reaches 64.5\%, $p=0.030$, for \$0.014 a task, in 0.25 s, with v0.19.0.", 0),
    (r"\includegraphics[width=0.48\textwidth]{a.pdf} \begin{verbatim}0.55\end{verbatim}", 0),
])
def test_a_0_to_1_number_in_the_prose_warns(tmp_path, text, numbers):
    hits, warnings = run(tmp_path, "0.12\n\\begin{document}\n" + text)
    assert hits == [] and sum(w.startswith("WARN main.tex:3: 0.64") for w in warnings) == numbers
    assert sum("right as it is for" in w for w in warnings) == bool(numbers), "what stays on 0-1 is said once"
    assert len(warnings) == numbers + bool(numbers)


@pytest.mark.parametrize("text, warned", [
    (r"\caption{\textbf{Ours leads.} We omit closed systems that score far above ours.}", True),
    ("Among closed systems that score far above ours, we include only one.", True),
    ("The table omits three agents\nfor their far higher scores.", True),
    (r"\caption{\textbf{Ours leads.} Selected systems. Bold and underline rank the rows shown.}", False),
    ("We omit the proof. Our agent scores higher on both suites.", False),
    ("% we omit systems that score far above ours", False),
])
def test_a_sentence_about_hidden_rows_warns(tmp_path, text, warned):
    hits, warnings = run(tmp_path, text)
    assert hits == [] and [w for w in warnings if "rows a table hides" in w] == warnings and len(warnings) == warned
    assert all(w.startswith("WARN main.tex:1: '") for w in warnings)


def test_each_sentence_about_hidden_rows_has_a_line_with_its_words(tmp_path):
    _, warnings = run(tmp_path, "We omit two agents that score higher.\nWe left out a system with a larger model.")
    assert [w.split(" says ")[0] for w in warnings] == [
        "WARN main.tex:1: 'omit two agents that score'", "WARN main.tex:2: 'left out a system with a larger'"]


def test_source_hygiene_warns_and_never_names_a_note_macro(tmp_path):
    body = "\n".join([
        r"\newcommand{\coauthor}[1]{\textcolor{blue}{#1}} \coauthor{a note}",
        r"Table \ref{tab:a} is 2x faster in $\mathcal{x}$ [VERIFY]",
        r"\includegraphics[width=1in]{figures/a.png}",
        r"% Table \ref{tab:b} in a comment",
    ])
    hits, warnings = run(tmp_path, body)
    assert hits == [] and len(warnings) == 5
    assert all("main.tex:2" in w or "main.tex:3" in w for w in warnings)


def test_float_first_cited_out_of_order_fails(tmp_path):
    aux = "".join(rf"\newlabel{{fig:{x}}}{{{{{n}}}{{1}}{{Cap}}{{figure.{n}}}{{}}}}" + "\n" for n, x in ((1, "a"), (2, "b")))
    hits, _ = run(tmp_path, "Figure~\\ref{fig:b} then\nFigure~\\ref{fig:a}", aux=aux)
    assert len(hits) == 1 and "Figure 2" in hits[0] and "Figure 1" in hits[0]
    assert run(tmp_path, "Figure~\\ref{fig:a} then\nFigure~\\ref{fig:b}", aux=aux)[0] == []
