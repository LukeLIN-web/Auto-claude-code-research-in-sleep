---
name: paper-float-compact
description: "Use when a paper's figures/tables sprawl across half-empty pages or the user asks to merge floats (合并表图 / 两个 subfigure / minipage 并排 / 大砍 caption / 明明能塞进单栏却占一整行). Consolidates related floats, cuts bloated captions, and repacks pages, one- or two-column (CVPR, ICRA, IROS, RSS) — verified by rendering the compiled PDF."
argument-hint: "[paper-dir-or-main.tex] [optional: which sections/floats]"
allowed-tools: Bash(*), Read, Grep, Glob, Write, Edit
---

# Paper Float Compaction

Merge related floats, cut bloated captions, and repack LaTeX pages — driven by
measurement (pdfinfo + page renders), not guesswork. A merge that "looks nice"
but exceeds `\textheight` silently produces an overflowing float or a lonely
float page, so every step below is budget-first. Repacking keeps the main
(hero) figure on the page `../shared-references/manuscript-craft.md` §4
assigns it.

## Step 0: Establish the page budget

```bash
grep -n "textwidth\|textheight\|fraction" <style>.sty main.tex
```

Record `\textwidth` and `\textheight` in pt (TMLR: 468pt x 650pt), and the float
fractions (`\topfraction`, `\bottomfraction`, `\floatpagefraction`). Every
decision below is "does image-height + caption-height fit the budget". In a
two-column venue also record `\columnwidth`, `\dbltopfraction`,
`\dblfloatpagefraction` and `dbltopnumber`, and read the next section first.

## Two-column venues (CVPR, ICCV, ICRA, IROS, RSS)

The CVPR author kit's `cvpr.sty`: `\textwidth` 6.875 in, `\columnsep` 0.3125 in
(a 3.28 in column), `\textheight` 8.875 in; every float fraction is set to 0.99,
`topnumber` / `bottomnumber` / `totalnumber` to 99, and `dbltopnumber` stays at
article's 2. Check the venue's own class rather than assuming these. What
changes against a one-column layout:

- **Two kinds of float.** `figure` / `table` sit in one column at
  `\columnwidth`; `figure*` / `table*` span both columns at `\textwidth`. Pick
  one before drawing: a full-width figure dropped into a column prints at about
  half its type size (`paper-figure-craft`, WYSIWYG law).
- **A `*` float goes only at a page top or on a float page.** `h` is ignored and
  `b` needs `stfloats` / `dblfloatfix`. It never lands on the page where its
  source sits — the top of the next page at the earliest. To land it on the page
  that first cites it, move its source up into the text of the page before, then
  re-check the `.aux` map (Step 1). A page-tall `*` float needs `p`: under
  `[t]` alone it waits for the next `\clearpage`, and every later float of its
  kind waits behind it.
- **At most `dbltopnumber` `*` floats at one page top** (2 under the CVPR kit); a
  third waits a page.
- **Under 0.99 fractions the one-column signature is rare.** A float page forms
  only when it is all but full and a text page may be 99% floats, so instead of a
  half-empty float page you see a page of stacked floats with a line or two of
  text, or floats drifting pages past their first citation. Fix it by moving the
  source and by splitting or shrinking floats, not by fractions — the kit's own
  comment says it trusts the author to move figures.
- **Merges.** Two narrow figures side by side need no minipage: the two columns
  already sit side by side, so make each a column float. The minipage pair
  (figure + table with `\captionof`, Step 3) is for inside a `*` float. A
  half-empty `figure*` is usually a column figure: redraw it at `\columnwidth`
  and re-measure its type. The appendix is often `\onecolumn`: there a narrow
  float takes a whole row again, so pair it (Step 3, item 2).
- **Caption height** at `\small` in a 3.28 in column is about half the
  full-width count per line (~48 characters, against ~95).

## Step 1: Inventory — map every float to its page, then look at the pages

```bash
# where is each float (and section) placed? The .aux already knows: \newlabel{lab}{{num}{page}}
python3 - <<'EOF'
import re
for lab,num,pg in re.findall(r'\\newlabel\{([^}]+)\}\{\{([^}]*)\}\{(\d+)\}', open("main.aux").read()):
    if lab.startswith(("fig:","tab:","sec:","app:")): print(f"p{int(pg):2d} {lab:28s} {num}")
EOF
```

The `.aux` map beats grepping caption words in `pdftotext`: one pass gives every
float, every section start, and the number each label renders as.

Judge a whole section on one contact sheet (`build_and_check.sh --sheet`, Step
5), then zoom to 75–100 dpi only on the pages that look wrong.

You are looking for: floats alone on >40%-empty float pages, related floats
split by a page break, floats that take a row they do not need (next
paragraph), and tables wrapped in `\resizebox{\textwidth}` that are *narrower*
than `\textwidth` (it magnifies them: delete it).

**A float that fits half a row must not take a whole one** (user 2026-12-26).
Stretching hides these: a two-column table set as a full-width `tabularx`, or a
five-bar chart drawn at `\textwidth`, leaves no white margin to notice. Judge by
natural width, not by the render: a table's is its plain `tabular` at
`\tabcolsep` 3pt, a chart's the narrowest width at which its labels stay at
7.5 pt without touching. Two neighbours whose natural widths add up to at most
.97`\textwidth` share a row (Step 3, item 2); in a two-column body, a float no
wider than `\columnwidth` is a column float.

## Step 1b: Audit the float barriers before blaming float sizes

If the document loads `placeins` (`grep -n placeins main.tex *.sty`), read
[references/float-barriers.md](references/float-barriers.md) before planning
any merge: a blank page before a section start is often a barrier artifact,
fixed by a package option, and no merge crosses a barrier.

## Step 2: Compute feasibility BEFORE editing

```bash
uv run "${CLAUDE_SKILL_DIR:-$ARIS_REPO/skills/paper-float-compact}/scripts/float_sizes.py" <build dir>
```

It lists every float's natural width and its height, then says of each pair of
neighbours `FITS`, `FITS TRIMMED` (once the citations leave the row names and
the headers stack) or by how many pt it is too wide, with the height stacked and
side by side; then the full-width floats that fit one column. A figure's width
is a floor (`>=`): look at the drawing before trusting it. For a pair you resize:

- printed image height = chosen width x (h/w of the PDF)
- caption height ≈ (chars / chars-per-line) x ~11.5pt; ~95 chars/line at
  \small full width, ~48 in a two-column venue's column
- Two floats share one float page only if sum + `\floatsep` ≤ `\textheight`.
- Top-float stacking is capped by `\topfraction` x `\textheight`, which is
  *stricter* than a float page.
- Print-size floor: shrinking a figure below the width it was drawn at shrinks
  its type with it; every printed glyph stays in 7.5–11 pt, measured as
  `paper-figure-craft` § Measuring the printed size does.

If images alone exceed the budget, the merge is infeasible unless captions are
cut (Step 4) or the figure is redesigned — say so instead of forcing it.

**Section tiling floor.** Before touching specifiers in a section, sum its
float heights (image × scale + caption lines × ~11.5pt) and its text, divide
by `\textheight`, and take the ceiling. If that equals the pages the section
occupies now, specifiers cannot help — the pieces simply do not tile — and
only a caption diet or a figure resize moves it.

## Step 3: Merge toolbox (cheapest ref-churn first)

1. **Co-paging via float specifiers — zero source restructuring.** Deferred
   `[htbp]` floats form a solo float page as soon as `\floatpagefraction`
   (default 0.5) is met; that is where half-empty float pages come from.
   Remove `p` (use `[t]`) to force top placement with text beneath; use `[tp]`
   when two floats should share a float page; consider
   `\renewcommand{\bottomfraction}{0.5}` so mid-size floats can close a text
   page. Zero reference churn.
2. **Two narrow floats side by side in one float — zero ref churn.** Figure +
   table, or two of a kind; both keep their own numbers and labels. Two of a
   kind take a plain `\caption` in each minipage; the one that differs from the
   environment takes `\captionof{figure}{…}` (package `caption`):

   ```latex
   \begin{table}[t]
   \begin{minipage}[t]{.485\textwidth}\vspace{0pt}\centering
     \caption{...}\label{tab:a} ... \end{minipage}\hfill
   \begin{minipage}[t]{.485\textwidth}\vspace{0pt}\centering
     ... \captionof{figure}{...}\label{fig:b} \end{minipage}
   \end{table}
   ```

   - `\vspace{0pt}` makes the top edges align; without it a picture hangs from its
     baseline. Leave about .03`\textwidth` between the two, or the captions run together.
   - Pair neighbours in source order, so no number changes, and floats of one
     topic and similar height. Unequal widths (.56 + .41) suit a table beside a small chart.
   - What makes a table too wide for half a row is usually its first column: drop
     the citations from the row names when the text already cites those systems, and
     name in the caption whatever a row name no longer says.
   - An undefined citation prints as "(?)". While the bibliography is incomplete,
     check the widths in the scratch copy with
     `\AtBeginDocument{\renewcommand{\cite}[1]{(Johansson et al., 2026)}}`, not
     with a stand-in bibliography file: agents do not write one (`citation-audit`).
   - A table that repeats the same rows for two samples needs no pair: the
     samples become column groups (`paper-table-craft`
     `references/marks-and-blocks.md`), and its height halves.
   - Leave a table full width when half a row breaks header words or overfills a
     line. Shorten captions together with the pairing: one takes twice the lines there.
3. **Two same-family tables → one float with `subtable` panels.** Each table
   becomes a `\begin{subtable}{\textwidth}` fragment with its own caption and
   label; a parent `table` float wraps both with a one-sentence parent caption.
   `\ref{tab:x}` then renders as "11a" — prose references keep working. If the
   tables are AUTO-GENERATED, change the *generator* to emit the fragment; the
   parent wrapper lives in the section .tex. Delete panel-caption words the
   parent caption now carries (e.g. the benchmark name).
   **Panels, not one tabular, whenever the rows are not on one protocol.** An
   identical column header is not enough: if the nominally same arm reads
   differently in the two tables (different head weights, crop cap,
   denominator marker), one tabular invites the cross-row comparison and
   then needs a group label plus a footnote to disown it. Two panels under a
   parent caption share the header definitions and keep the comparisons
   apart. Stack full-width panels with `\par\medskip` between them; the
   parent float carries no `\label` of its own.
4. **Two figures → one figure with subfigures** only when a shared caption
   genuinely helps; co-paging (1) achieves the same visual result without
   renumbering.

## Step 4: Caption diet (大砍 caption)

What a caption holds is `paper-table-craft` § What a caption is: a bold
takeaway, then the float's own legend. Cut the four things that section
names, plus:

- caveats and protocol notes → section prose;
- anything the figure already draws (legend entries, panel titles, axis
  labels): open the fig script or read the rendered figure first;
- content duplicated from a sibling float's caption (after a merge, the parent
  caption owns the shared setup).

Discipline:

- **Grep before deleting.** Every sentence you cut is either (a) verifiably
  present in prose/figure already, or (b) relocated into the section's prose in
  the same edit, or (c) demonstrably disposable meta-narration. Unique facts
  (a percentage, a protocol detail) must land in prose, never vanish.
- Rewrite the caption whole; don't trim word-by-word.
- Don't upgrade claims while shortening.
- Respect house caption rules (e.g. no cross-references, no result numbers,
  length gates) — run the project's caption checker if it has one.

## Step 5: Verify loop (never trust the first compile)

Build with `paper-compile`'s `build_and_check.sh <paper dir> <OUT> --base <before>`:
it prints the page counts, the pages whose text changed, the labels renumbered
and each overfull box with its file, and writes the pictures: every changed page,
and one sheet of the pages that only moved. Look at both.

Iterate: a merged float that lands alone and centered on a page means 'p' was
chosen — check height vs `\topfraction`, then adjust specifier or shave the
caption/figure a few pt. Expect 2–4 compile-inspect rounds; margins are often
within 10pt of the budget.

**Run the variants in scratch copies, in parallel, never in the shared
checkout.** Each variant is an `rsync` of the paper dir (minus `.git` and
build products) plus a few `sed` lines, built with `latexmk`; one build is
about a minute, and 4–6 run side by side. Print one line per variant — page
count, the page the body ends on, Overfull count — plus the `.aux` float map
from Step 1, and compare maps, not impressions. Only the winning variant's
edits go into the real checkout, through the project's own build script.

The edit changed nothing but placement when no label is renumbered and the pages
whose text changed are the ones whose floats or captions you touched.

## Step 6: Report

State page count before/after, then one row per pair of neighbouring floats: the
two natural widths, the summed height, and merged (with the ref form it
produces, e.g. "Table 11a") or why not; then each caption cut with where its
content went. A report without that table has skipped Step 2. Leave pushing
(Overleaf sync etc.) to the user unless told otherwise.

## Footguns learned the hard way

- Two deferred floats that together just clear `\floatpagefraction` form a
  float page and all text moves off it; raising the fraction only helps if
  their sum is actually below the new threshold — measure the two heights
  from the render before assuming.
- The shared checkout may change under you mid-session (figures regenerated,
  captions touched): re-grep the exact on-disk string before every Edit, and
  re-check that a rewritten caption still matches the *current* figure.
