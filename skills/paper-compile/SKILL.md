---
name: paper-compile
description: "Compile LaTeX paper to PDF, run the source and PDF gates, and verify output. Use when user says \"编译论文\", \"compile paper\", \"build PDF\", \"生成PDF\", or wants to compile LaTeX into a submission-ready PDF."
argument-hint: "[paper-directory]"
allowed-tools: Bash(*), Read, Write, Edit, Grep, Glob
---

# Paper Compile: LaTeX to Submission-Ready PDF

Compile the LaTeX paper, run the gates and look at the pages: **$ARGUMENTS**

## Build and check

One command builds the paper outside its directory (which holds only the paper's own files), runs the gates and
prints the page counts. The project's paper rules give the TeX Live path and the `--leak` words.

```bash
S="${CLAUDE_SKILL_DIR:-$ARIS_REPO/skills/paper-compile}/scripts"
PATH=<TeX Live bin>:$PATH bash "$S/build_and_check.sh" <paper dir> <OUT> --leak '<project hosts and hardware>'
#   --ref HEAD       build the commit, not the open files: in a clone other sessions edit, their half-finished
#                    edit is not compiled
#   --base <ref>     build that commit too and report only what is new since; pages whose text changed
#   --render 3,7-9   those pages as OUT/page-N.png
#   --engine xelatex (CJK, custom fonts) or lualatex; --root <file> when it is not main.tex
```

Exit 0: the gates pass, or with `--base` nothing new fails. Exit 1: a gate fails. Exit 2: no PDF; it prints the TeX
error. Fix that in the source and run it again; never delete the user's source files. For a change to an existing
paper, use `--base <the commit before the change>`.

- **Pages.** Report the total pages and the page the Conclusion ends on. Whether and when to act on the page limit is
  the project's rule.
- **Undefined citations.** Report the count, and that this change did not raise it. The bibliography is read-only for
  agents (`citation-audit`); send missing keys to `/bib-links-page`.

### Gates

`build_and_check.sh` runs all of them; each also runs alone (`uv run <script>` installs what it needs).

- **LaTeX log**: no undefined `\ref`, no `Overfull \hbox`, no `Float too large` warnings.
- **`check_tex.py main.tex --aux <OUT>/main.aux`** reads `main.tex` and every file it `\input`s. It fails on:
  - a caption, generated or hand-written, that points at another float, runs past 1200 characters or has a number in
    its bold takeaway (rule: `paper-table-craft`, `paper-figure-craft`);
  - a line, comments included, that names a repo-internal path or a `--leak` word: the `.tex` ships to Overleaf,
    co-authors and the submission source as is;
  - a float first cited before a lower-numbered float of its series (Figure 4 before Figure 3; an appendix's A.1, A.2
    is its own series; a float never cited counts as cited last). Fix by moving the float's source or reordering the
    sentences, never by citing the earlier float out of context;
  - `\extracolsep{\fill}` in a table with a tinted row, which prints the tint in pieces (`paper-table-craft`).

  Its `WARN` lines do not fail the build: the source hygiene of
  [`../shared-references/manuscript-craft.md`](../shared-references/manuscript-craft.md) §5, a caption over 600
  characters (rewrite it whole, `paper-table-craft`), a header arrow without a unit, a table column, table row or
  prose number on a 0–1 scale (a proportion prints as a percentage, `paper-table-craft`; a correlation, a distance, a
  setting or an AUC kept on 0–1 stays), and `[VERIFY]` markers.
- **`check_table_font.py`** (`paper-table-craft`'s) measures every table's printed type size in the PDF. It fails on a
  table under 7.5 pt, one it cannot measure, and tables not all set at one size. Fix by the gutter or the structure,
  never `\resizebox`.
- **`check_runts.py main.pdf`** lists paragraphs whose last line is shorter than half the column. While editing, runts
  are neither fixed nor listed; they are cleared in one go at `/paper-polish` (user 2026-11-16;
  `paper-polish/references/short-last-lines.md`).

## Look at the pages

Render the pages the change touched and look at them; the gates do not see these:

- figures: readable labels, distinguishable colors, no missing image;
- layout: no heading stranded at the foot of a column, no awkward page break, no content past the margins;
- floats near their first reference in the text;
- tables: aligned columns, consistent decimals.

## Co-author note macros stay

Fork rule, user rulings 2026-08-06 and 2026-08-10. A color note macro named after a co-author, the notes written in
it, and notes in `\red`, `\todo` or `\TODO` are not cleaned while editing, even at zero uses, and even when a
submission checklist asks to strip them: that is advice for an arXiv final, and whether to strip is the authors' call.
Give the macro's definition a `keep; do not strip` comment and one empty use after `\maketitle`, so it is not removed
as dead code. Why: removing it breaks the co-authors' way of leaving notes in the web editor.

## Before submission

- **Anonymous**: no author names, affiliations, or self-citations that reveal identity.
- **Fonts embedded**: `pdffonts main.pdf | awk 'NR>2 && $(NF-4)!="yes"'` prints only fonts that are not embedded; some
  venues reject those.
- **`[VERIFY]` markers** (left by `/paper-write` on an unverified citation or fact): none in the PDF text. Find the
  correct information or ask the user.
- The appendix starts after `\newpage\appendix`; the file is under the venue's size limit.
