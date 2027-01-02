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
#   --base <ref>     build that commit too and report only what is new since: labels renumbered, pages whose text
#                    changed (written as OUT/page-N.png), pages that only moved (one sheet, OUT/moved.png)
#   --render <items> these pages instead: 3, 7-9, a label (tab:main), changed; none for no pictures
#   --sheet <items>  those pages on one contact sheet, OUT/sheet.png: 14-20 to judge a section, or changed
#   --engine xelatex (CJK, custom fonts) or lualatex; --root <file> when it is not main.tex
```

Exit 0: the gates pass, or with `--base` nothing new fails. Exit 1: a gate fails. Exit 2: no PDF; it prints the TeX
error. Fix that in the source and run it again; never delete the user's source files. For a change to an existing
paper, use `--base <the commit before the change>`.

- **Pages.** Report the total pages and the page the Conclusion ends on. Whether and when to act on the page limit is
  the project's rule.
- **Undefined citations.** Report the count, and that this change did not raise it.

### Gates

`build_and_check.sh` runs all of them and prints what is wrong with each hit; each also runs alone (`uv run <script>`
installs what it needs, and its header says what it checks).

- **LaTeX log**: no undefined `\ref`, no `Overfull \hbox`, no `Float too large` warnings.
- **`check_tex.py`**: captions, repo-internal paths, the order floats are first cited in, tints cut into pieces. Its
  `WARN` lines do not fail the build; look at each once.
- **`check_table_font.py`** (`paper-table-craft`'s) measures every table's printed type size in the PDF. It fails on a
  table under 7.5 pt, one it cannot measure, and tables not all set at one size. Fix by the gutter or the structure,
  never `\resizebox`. A figure with type under 7.5 pt is listed and does not fail; redraw it if this change drew or
  edited it (`paper-figure-craft`).
- **`check_runts.py main.pdf`** lists paragraphs whose last line is shorter than half the column. While editing, runts
  are neither fixed nor listed; they are cleared in one go at `/paper-polish` (user 2026-11-16;
  `paper-polish/references/short-last-lines.md`).

## Look at the pages

Open the pages the change touched, and `moved.png` when floats moved; the gates do not see the layout, or a figure's
labels and colors. A change to a drawing alone changes no text: render its label (`--render fig:<label>,changed`).
To draft a float before it enters a shared clone, copy the paper directory to scratch and run the same command on the
copy without `--ref`, with `--render fig:<label>`.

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
- **`[VERIFY]` markers** (`/paper-write` leaves them on what it could not verify): none left; `check_tex.py` lists them.
- The appendix starts after `\newpage\appendix`; the file is under the venue's size limit.
