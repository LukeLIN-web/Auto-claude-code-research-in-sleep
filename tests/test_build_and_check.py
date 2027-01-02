"""paper-compile/scripts/build_and_check.sh, run with the real latexmk on a small two-column paper."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

pytest.importorskip("pymupdf")
pytestmark = pytest.mark.skipif(not (shutil.which("latexmk") and shutil.which("pdflatex")), reason="needs LaTeX")

SCRIPT = Path(__file__).resolve().parents[1] / "skills/paper-compile/scripts/build_and_check.sh"
WORDS = "The loop reads the picture and then writes the next program for the same task. "
WIDE = r"\noindent\rule{1.4\columnwidth}{1pt}" + "\n\n"
MAIN = r"""\documentclass[twocolumn]{article}
\begin{document}
\section{Introduction}
\input{sec/intro}
\section{Conclusion}
\input{sec/end}
\section*{Impact Statement}
None.
\end{document}
"""


def git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args], cwd=cwd, check=True,
                   capture_output=True)


@pytest.fixture
def paper(tmp_path):
    root = tmp_path / "paper"
    (root / "sec").mkdir(parents=True)
    (root / "main.tex").write_text(MAIN)
    (root / "sec/intro.tex").write_text(WORDS * 120 + "See~\\cite{known}.\n")
    (root / "sec/end.tex").write_text(WORDS * 4 + "\n")
    git(root, "init", "-q")
    git(root, "add", ".")
    git(root, "commit", "-qm", "first")
    return root


def run(paper, *args, out=None):
    r = subprocess.run(["bash", SCRIPT, paper, out or paper.parent / "out", *args], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def edit(paper, name, old, new):
    path = paper / "sec" / name
    text = path.read_text()
    assert old in text
    path.write_text(text.replace(old, new, 1))


def test_a_clean_paper_passes_and_its_directory_is_left_alone(paper):
    before = sorted(p for p in paper.rglob("*") if ".git" not in p.parts)
    code, text = run(paper, "--render", "1")
    assert code == 0, text
    assert text.splitlines()[-1] == "OK: the gates pass"
    assert "pages: 3; the Conclusion ends on page 3" in text
    assert "undefined citations" in text and "/bib-links-page): 1\n" in text  # printed, never a failure
    assert (paper.parent / "out/page-1.png").exists()
    assert sorted(p for p in paper.rglob("*") if ".git" not in p.parts) == before


def test_the_conclusion_ends_where_its_text_does_not_where_the_next_heading_starts(paper):
    edit(paper, "end.tex", "The loop", WORDS * 120 + "Last words.\n\\clearpage\n%")
    code, text = run(paper)
    assert code == 0, text
    pages = subprocess.run(["pdftotext", paper.parent / "out/main.pdf", "-"], capture_output=True, text=True).stdout.split("\f")
    last = next(i for i, page in enumerate(pages, 1) if "Last words." in page)
    assert "Impact Statement" in pages[last] and f"the Conclusion ends on page {last}\n" in text


def test_out_inside_the_paper_is_refused(paper):
    code, text = run(paper, out=paper / "build")
    assert code == 2 and "inside the paper directory" in text
    assert not (paper / "build").exists()


def test_a_broken_build_exits_2_with_the_tex_error(paper):
    edit(paper, "end.tex", "The loop", r"\nosuchmacro")
    code, text = run(paper)
    assert code == 2 and "Undefined control sequence" in text and "nosuchmacro" in text


def test_ref_builds_the_commit_not_the_open_edit(paper):
    edit(paper, "end.tex", "The loop", r"\nosuchmacro")
    code, text = run(paper, "--ref", "HEAD")
    assert code == 0, text
    assert r"\nosuchmacro" in (paper / "sec/end.tex").read_text()


def test_base_leaves_out_what_was_already_there(paper):
    edit(paper, "end.tex", "The loop", WIDE + "The loop")
    git(paper, "commit", "-qam", "too wide")
    assert run(paper)[0] == 1
    edit(paper, "end.tex", WIDE, "\n\n" + WIDE)  # the same box, on other lines
    edit(paper, "intro.tex", "~\\cite{known}", "~\\cite{known,added}")
    code, text = run(paper, "--base", "HEAD")
    assert code == 0, text
    assert r"Overfull \hbox: 0 new, 1 in all" in text
    assert "1 new, 2 in all\n  added\n" in text
    assert "pages whose text changed: 2" in text
    edit(paper, "intro.tex", "The loop", WIDE + "The loop")
    code, text = run(paper, "--base", "HEAD")
    assert code == 1 and r"Overfull \hbox: 1 new, 2 in all" in text
    assert text.splitlines()[-1] == r"FAIL: Overfull \hbox"


def test_oversized_float_fails_even_when_latex_produces_a_pdf(paper):
    figure = r"\begin{figure}\rule{1pt}{1.2\textheight}\end{figure}"
    edit(paper, "end.tex", "The loop", figure + "\nThe loop")
    code, text = run(paper, "--base", "HEAD")
    assert code == 1 and "Float too large: 1 new, 1 in all" in text
    assert "Float too large for page by" in text and text.splitlines()[-1] == "FAIL: Float too large"
    git(paper, "commit", "-qam", "too tall")
    edit(paper, "end.tex", figure, "\n\n" + figure)
    code, text = run(paper, "--base", "HEAD")
    assert code == 0 and "Float too large: 0 new, 1 in all" in text


def test_an_undefined_ref_fails(paper):
    edit(paper, "end.tex", "The loop", "Section~\\ref{sec:gone} says the loop")
    code, text = run(paper)
    assert code == 1 and text.splitlines()[-1] == r"FAIL: undefined \ref" and "  sec:gone\n" in text


def test_a_project_word_fails_only_when_given(paper):
    edit(paper, "end.tex", "The loop", "The loop on myhost7")
    code, text = run(paper)
    assert code == 0 and "no --leak given" in text
    code, text = run(paper, "--leak", "myhost[0-9]")
    assert code == 1 and "sec/end.tex:1: repo-internal path" in text and "no --leak given" not in text


def test_an_overfull_box_is_reported_with_the_file_it_is_in(paper):
    (paper / "sec/deep.tex").write_text(WORDS + "\n\n" + "Unclosed (once, (twice \\mbox{" + "wide" * 30 + ")}\n\n" + WORDS)
    edit(paper, "intro.tex", "The loop", "\\input{sec/deep}\n\nThe loop")
    edit(paper, "end.tex", "The loop", WIDE + "The loop")
    code, text = run(paper)
    assert code == 1
    boxes = [line.split(": ")[0].strip() for line in text.splitlines() if "pt too wide" in line]
    assert boxes == ["sec/deep.tex", "sec/end.tex"], text
    # a file's last paragraph, which TeX ends only in the next file
    edit(paper, "end.tex", WIDE, "")
    (paper / "sec/deep.tex").write_text(WORDS + "\n\n" + WORDS + "\\mbox{" + "wide" * 30 + "}\n")
    edit(paper, "intro.tex", "\\input{sec/deep}\n\n", "\\input{sec/deep}\n\\input{sec/next}\n")
    (paper / "sec/next.tex").write_text("\\par The next file.\n")
    boxes = [line for line in run(paper)[1].splitlines() if "pt too wide" in line]
    assert len(boxes) == 1 and boxes[0].startswith("  sec/deep.tex: ") and "at lines 3--1" in boxes[0], boxes


def test_render_takes_labels_and_the_changed_pages(paper):
    table = "\\begin{table}[p]\\caption{A table}\\label{tab:late}x\\end{table}"
    main = (paper / "main.tex").read_text()
    # an appendix that counts its pages from 1 again: the printed number is not the page's place in the PDF
    (paper / "main.tex").write_text(main.replace("\\begin{document}", "\\usepackage{hyperref}\n\\begin{document}").replace(
        "\\end{document}", "\\clearpage\\setcounter{page}{1}\\section{More}" + table + "\n\\end{document}"))
    git(paper, "commit", "-qam", "appendix")
    edit(paper, "end.tex", "The loop", "One new sentence. The loop")
    code, text = run(paper, "--base", "HEAD", "--render", "1,tab:late,tab:gone,changed")
    assert code == 0, text
    pages = subprocess.run(["pdftotext", paper.parent / "out/main.pdf", "-"], capture_output=True, text=True).stdout.split("\f")
    late = next(i for i, page in enumerate(pages, 1) if "A table" in page)
    new = next(i for i, page in enumerate(pages, 1) if "One new sentence" in page)
    assert f"render tab:late: {late}\n" in text and "render tab:gone: no such page or label\n" in text
    assert f"render changed: {new}\n" in text
    assert sorted(p.name for p in (paper.parent / "out").glob("page-*.png")) == [f"page-{n}.png" for n in sorted({1, late, new})]
    for option in ("--render", "--sheet"):
        code, text = run(paper, option, "changed")
        assert code == 2 and f"{option} changed" in text and "needs --base" in text


def pngs(paper):
    return sorted(p.name for p in (paper.parent / "out").glob("*.png"))


def test_with_a_base_the_changed_pages_are_rendered_and_the_moved_ones_share_a_sheet(paper):
    paragraphs = "\n\n".join(f"Paragraph {i} opens here. " + WORDS * 6 for i in range(40))
    edit(paper, "intro.tex", "The loop", paragraphs + "\n\nThe loop")
    git(paper, "commit", "-qam", "longer")
    edit(paper, "intro.tex", "Paragraph 2 opens here. " + WORDS * 6, "One new sentence. " + WORDS * 9)
    code, text = run(paper, "--base", "HEAD")
    assert code == 0, text
    assert "  pages whose text changed: 1\n" in text and "  pages that only moved: 2-" in text, text
    assert "render changed: 1\n" in text and pngs(paper) == ["moved.png", "page-1.png"]
    assert text.splitlines()[-2].startswith("rendered: page-1.png moved.png (2-")
    code, text = run(paper, "--base", "HEAD", "--render", "none", "--sheet", "1-2")
    assert code == 0 and "  pages whose text changed: 1\n" in text
    assert "rendered: sheet.png (1-2)" in text and pngs(paper) == ["sheet.png"], "the last run's pictures are gone"
    assert "rendered: sheet.png (1)" in run(paper, "--base", "HEAD", "--render", "none", "--sheet", "changed")[1]
    assert "rendered" not in run(paper)[1]


def test_a_table_cell_that_becomes_a_number_printed_elsewhere_is_a_change(paper):
    table = "\\begin{table}[t]\\begin{tabular}{lcc}Ours & 54 & 12 \\\\ Theirs & 55 & 12 \\\\\\end{tabular}\\end{table}\n"
    edit(paper, "end.tex", "The loop", table + "The loop")
    git(paper, "commit", "-qam", "a table")
    edit(paper, "end.tex", "Ours & 54", "Ours & 55")
    text = run(paper, "--base", "HEAD", "--render", "none")[1]
    assert "pages whose text changed: 3\n" in text and "pages that only moved: none\n" in text, text


def test_a_renumbered_label_is_named(paper):
    table = "\\begin{table}[t]\\caption{A table}\\label{tab:%s}x\\end{table}\n"
    edit(paper, "end.tex", "The loop", table % "old" + "The loop")
    git(paper, "commit", "-qam", "a table")
    assert "labels renumbered: none\n" in run(paper, "--base", "HEAD")[1]
    edit(paper, "end.tex", table % "old", table % "new" + table % "old")
    assert "labels renumbered: tab:old 1 -> 2\n" in run(paper, "--base", "HEAD")[1]


def test_a_figure_with_small_type_is_named_and_does_not_fail(paper):
    figure = ("\\begin{figure}[t]\\centering\\fbox{\\fontsize{6}{7}\\selectfont small label}\\caption{A drawing}"
              "\\label{fig:small}\\end{figure}\n")
    edit(paper, "end.tex", "The loop", figure + "The loop")
    code, text = run(paper)
    assert code == 0, text
    assert "figure type under 7.5 pt" in text and "min  6.0 pt" in text and "UNDER 7.5 pt" in text


def test_with_a_base_a_figure_whose_smallest_type_stayed_is_not_new(paper):
    def figure(size, label="small"):
        return ("\\begin{figure}[t]\\centering\\fbox{\\fontsize{6}{7}\\selectfont small \\fontsize{%d}{12}\\selectfont %s}"
                "\\caption{A drawing}\\end{figure}\n" % (size, label))

    edit(paper, "end.tex", "The loop", figure(10, "large") + "The loop")
    git(paper, "commit", "-qam", "a figure")
    edit(paper, "end.tex", figure(10, "large"), figure(8, "author's"))  # the quote changes how the line quotes it
    text = run(paper, "--base", "HEAD", "--render", "none")[1]
    assert "figures.all): 0 new, 1 in all" in text, text
    edit(paper, "end.tex", "{6}{7}", "{5}{6}")
    text = run(paper, "--base", "HEAD", "--render", "none")[1]
    assert "figures.all): 1 new, 1 in all" in text and "min  5.0 pt" in text, text


def test_with_a_base_only_the_added_0_to_1_number_is_new(paper):
    edit(paper, "end.tex", "The loop", "It scores 0.645 and 0.51. The loop")
    git(paper, "commit", "-qam", "two scores")
    edit(paper, "end.tex", "It scores", "Another paragraph.\n\nIt reaches 0.72. It scores")
    text = run(paper, "--base", "HEAD", "--render", "none")[1]
    assert "warnings: 1 new, 4 in all\n  WARN sec/end.tex:3: 0.72 on a 0-1 scale" in text, text


def test_with_a_base_only_a_new_or_longer_caption_over_the_stop_fails(paper):
    def captioned(length, head="A table. "):
        return "\\begin{table}[t]\\caption{" + head + "word " * ((length - len(head)) // 5) + "}x\\end{table}\n"

    edit(paper, "end.tex", "The loop", captioned(1000) + "The loop")
    git(paper, "commit", "-qam", "a long caption")
    assert "caption is 9" in run(paper)[1]
    edit(paper, "end.tex", captioned(1000), captioned(900, "One table. "))
    code, text = run(paper, "--base", "HEAD")
    assert code == 0 and "check_tex: 0 new, 1 in all" in text, text
    edit(paper, "end.tex", captioned(900, "One table. "), captioned(1100))
    code, text = run(paper, "--base", "HEAD")
    assert code == 1 and "check_tex: 1 new, 1 in all" in text and "rewrite it whole to about 600" in text


def test_an_option_without_its_value_is_refused(paper):
    code, text = run(paper, "--base")
    assert code == 2 and "--base needs a value" in text
