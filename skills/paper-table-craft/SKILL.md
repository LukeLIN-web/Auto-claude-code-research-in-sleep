---
name: paper-table-craft
description: "What belongs in a paper table — a cell is a value, never a sentence; a caption opens with the takeaway, then is the table's own legend, never a glossary or a restatement of its rows. Carries the user's table rulings that hold for every paper (no CIs or p-values, no Δ column beside both compared levels, caption above, no n column, every printed number traceable), the cut classes for a table that has grown prose, and the rule for how many result numbers the prose may print (one or two per sentence, four pairs per paragraph). Use when the user says 正文写几个数, 数字太多, 表太啰嗦, 删减表格, 附录表太多数字, 没有论点的数据, 不应该罗列, 这个表怎么写, caption 太长, caption 在枚举, 表里能不能写 CI, 这行要不要留, 加一列, 表不一致, 乱七八糟, 行名不统一, 这个数哪来的, 行名看不懂, 一格好几行, 表里有空行, 行名折行, 表太窄, 浪费左右空间, 'trim this table', 'what goes in the caption', 'the rows are inconsistent', when table cells have turned into sentences, and right after a table is made from a paragraph or a row is added or renamed (step 6's sweep). Not for building the table (the project's paper CLAUDE.md)."
argument-hint: "[table-label-or-file]"
allowed-tools: Bash(*), Read, Write, Edit, Grep, Glob
---

# Paper Table Craft: a cell is a value, not a sentence

Working on: **$ARGUMENTS**

**Result numbers in the prose** (user 2026-08-01, relaxed 2026-11-11
「句子里可以写一两个数字. 但是不要太多」). A number's home is a table or a figure;
the prose points at it (`Table~\ref{}`, `Figure~\ref{}`) and copies a number
only as evidence for its sentence's claim or to give its magnitude. In the main
text's sections:

- **A sentence carries at most one or two result numbers** (a success rate, a
  Δ, a share), usually one comparison: ours against a baseline. Each is copied
  from a float or the appendix the paper already prints, checked against the
  paper's source of record first. A configuration or protocol constant (a step
  budget, a task count) is not a result number.
- **A paragraph carries at most four pairs** (`a% against b%`; user 2026-11-16
  「每段不超过 4 对数把」).
- **A paragraph that reports a pair per benchmark or per variant is rewritten** as
  one verdict per group of benchmarks and one answer per ablation question,
  then the reason (how: `../shared-references/manuscript-craft.md` §2,
  Experiments).
- **Three or more values of one quantity are a series**: a shape word instead,
  `paper-prose-tighten` class 10.
- **No p-value and no count of discordant pairs.**
- **A magnitude given without a number takes a shape word**: `clearly`,
  `substantially`, `slightly`, `barely moves`, `exactly level`.
- **Adding or deleting a number never changes the claim's strength.**

The appendix may keep more numbers, never a series. The Abstract's headline
numbers follow `manuscript-craft.md` §2, Abstract. `research-paper-writing`'s
`scripts/check_draft.py <section>.tex` warns on a sentence with more than two
numbers and a paragraph with more than four pairs.

## The one test

For every cell:

> **Is this a value, or a sentence explaining a value?**

Keep the value. A clause that explains it either already exists in the prose
(check — it usually does) or belongs there, not here.

For every column:

> **Does a reader compare down it?**

If nothing is compared, it is not a column. Two rows carrying halves of one
fact are one row.

## Rulings (do not relitigate; cite the date if asked to reverse)

They hold for a table in the paper and on an HTML page alike (the closed-model ruling names the one exception); an HTML page's widths (the table fits the screen, nothing scrolls sideways) are `paper-readiness-page`'s.

Each ruling below is its rule sentence and date. How it applies, its exceptions and the user's words are in the reference file named over its group: read that file before applying a ruling, citing it, or answering a request to reverse it.

**Marks and blocks**: [references/marks-and-blocks.md](references/marks-and-blocks.md)

- **Methods are rows; what they are compared under (benchmarks, base models, judges) are columns.**
- **Our method is the last row of every comparison table.**
- **No confidence intervals in any table.** 2026-08-01
- **A table that prints both compared levels carries no Δ column or Δ row.** 2026-08-23
- **No p-values.** 2026-07-30, 2026-12-21
- **One owner per mark.**
- **Mark the first and second place in every result column of a comparison table.** 2026-12-05
- **The marks rank only cells that differ in what the table studies.** 2026-12-12
- **Systems that run on a closed model sit in a block of their own, in every comparison table.** 2026-12-05
- **A comparison table keeps, per benchmark, the best closed row, the first and second open rows, and ours with the controls its claim is made against.** 2026-12-08
- **A model a borrowed source lists both with and without thinking prints once, with thinking.** 2026-12-12
- **A system × benchmark matrix is for rows measured on most of its columns, unless each benchmark reports one quantity.** 2026-12-05, 2026-12-08, 2026-12-14
- **Every cell in a comparison table is on the same protocol.**

**Row labels and widths**: [references/row-labels-and-widths.md](references/row-labels-and-widths.md)

- **One table, one naming pattern; the rows a sentence compares sit together.** 2026-11-23, 2026-12-07
- **A row label says of each qualifier whether the row has it.** 2026-11-27
- **A row or column is named by the field's usual word for the quantity.** 2026-11-27
- **A row label prints on one line when the rest of its row does, and no cell prints past two lines.** 2026-12-09, 2026-12-12
- **A full-width table spans the text width.** 2026-12-12
- **A table's printed type size is measured, never scaled into place.**

**Number formats**: [references/number-formats.md](references/number-formats.md)

- **Every accuracy, recall, coverage and success cell prints at one decimal, in every table.** 2026-09-09
- **A score on a 0–1 scale prints as a percentage.** 2026-12-08
- **A unit goes in the column header, not in the caption or the cells.** 2026-11-21
- **A number of more than four digits prints in `k`, and one quantity keeps one number format in every table and in the prose.** 2026-11-23, 2026-12-07
- **An empty result cell prints `--`, and the legend reads `--: not reported`.** 2026-11-16
- **Every printed number can be traced by the reader.** 2026-11-27, 2026-12-07, 2026-12-08, 2026-12-12

**Rows, columns and captions**: [references/rows-columns-and-captions.md](references/rows-columns-and-captions.md)

- **Caption above the tabular.** 2026-08-05
- **Caption carries no numbers, no pointer at another float.**
- **A fired caption gate means rewrite the caption whole.**
- **`n` is not a column, a row or part of a cell or header, in a protocol or sample table too.** 2026-08-23, 2026-09-09, 2026-12-18
- **A small table whose columns another table already has is merged into that table.** 2026-11-20
- **A cell prints its number, never a pointer at another table.** 2026-12-09
- **A table whose one value column takes two or three labels is prose.** 2026-11-23
- **Cost and time are drawn, never tabulated.** 2026-12-14, 2026-12-16
- **A row or column is printed only if a claim reads it; a sentence that says what the table lists is not one.** 2026-11-21, 2026-12-18
- **An edit asked for a table leaves the prose.** 2026-11-15

## What a caption is

This section is the caption rule for every float, figures included;
`paper-figure-craft` adds only what a graphic has that a table does not.

**First sentence: the takeaway** (user, 2026-11-01), the float's one conclusion in
the prose's own words and strength (`significant`, a direction), no number. A takeaway that carries two conclusions may be
two bold sentences (user 2026-11-16「能拆成两句粗体」). A takeaway never carries an exception
(`leads on all but Bench-6`, `except Baseline-C`); `paper-prose-tighten` class 14
says how to restate it. Its subject is the method, as in the paper's result
sentences: `<Method> trains on fewer samples than Baseline-B`,
not `Baseline-B trains on more samples than <Method>`
(user 2026-11-23「还是应该用 <method> 作为主语」). Then the legend for *this* float: what is
measured, the symbols, the definition of each column (in a figure, the axes and
what a panel is). Nothing that defers to
prose; a takeaway is not a restatement of rows, but a row-by-row recital is.

**The takeaway is what only this float shows**, not the summary result another
float already prints (user 2026-11-23「caption 不就是应该说 提升是分布在多数⟨unit⟩上吗.
不然都看不懂.」). Before writing it, ask what a reader learns here that the
summary table cannot tell them, and write that. A float that splits a result
(per object, per task, per subset, per step) states what the split shows:
whether the gain is spread across most units or comes from a few, and where it
reverses. Restating the aggregate (`<Method> significantly outperforms
Baseline-A on Bench-B`) leaves the reader unable to see why the float exists.
When the float carries its own test (a test over units, not over samples),
the takeaway may add it in the strength it supports (`... on most objects,
and significantly so compared object by object`). Change the prose sentence
that cites the float in the same edit, so the caption is never stronger than
the text. If nothing beyond the aggregate can be named, the float has no
takeaway of its own, and that goes to the author as a question about whether
to keep it.

**A takeaway that says less than the prose is right.** It names the most
important finding only; when the text claims more cells (another significant
step, another benchmark), that is how it should be. "Caption narrower than the
text" is not a finding: it goes in no polish disposition, audit, blind-read
reconciliation or reply (user 2026-11-22「以后不要汇报了，caption本来就应该只说最重要的」).
A caption that **contradicts** the text, or overclaims (a significance word or a
scope the evidence does not support), is still reported.

**A table of settings still opens with what the method gains.** A protocol or
configuration table (how a baseline was matched, what each variant trains on)
has no result cells, and a takeaway that recites the settings (`with matched
data, the variants see as many samples as <Method>`) tells the reader nothing
about why the table is there. Open with the result the settings make fair, in
the strength the prose gives it: `<Method> significantly outperforms the
variants on Bench-B even with matched data, where they see as many samples
and train for more steps` (user 2026-11-27「也没讲出来 <method> 好在哪里」).

**A legend item for a row qualifier says what the row does, not what set the
word denotes.** `Shared scenes: the scenes with both an A and a B` leaves the
reader to work out what a row so labelled trains on, and why the word matters.
Write `Shared scenes: the row trains only on the scenes that yielded both an A
and a B; the other rows train on every scene that yielded theirs`, and name the
unit in plain words once if the float is the first place a reader meets it
(user 2026-11-27「还是看不懂」).

Four ways it stops being that:

- **It restates its own rows.** "Both pruned variants share the same dense backbone at
  the same sparsity and layer schedule" — three rows of the table, in a sentence.
- **It becomes a glossary.** A caption defines only what exists nowhere else:
  its own column names, its own axes, its own marks (`\ddag`, bold, `---`), and
  the symbols drawn on the panels. A term the prose already defines — `baseline`,
  `ensemble`, `pp`, a paired interval, a grid spacing — gets no clause here, however
  useful one would be to a reader holding the float alone. **A caption is not
  required to be self-contained.** That requirement is the only door a glossary
  comes through, and what it buys is one word with N authorities, sitting in the
  least-scanned strings in the paper. A term's landing place is the one sentence
  of prose that defines it. (User ruling, 2026-08-26: "the body explains it, so
  do not define it in the caption.")
- **It explains how to read the conclusion**, or what reservations that reading
  carries. That is prose; for an appendix float, the prose of the section it
  sits in.
- **It enumerates.** When the rows or panels vary one factor (base models,
  benchmarks, seeds, settings), the caption names the factor, not each level:
  `With the other five base models on Bench-A, and with Model-B on Bench-C,
  <Method> also outperforms Variant-D` becomes `Ablation on other base models:
  on Bench-A, <Method> also outperforms Variant-D`. The float already shows which
  model sits on which benchmark. A list often carries the claim's scope: before
  collapsing it, read every cell the factor now covers, and keep the scope the
  list drew (`on Bench-A`) if the claim fails anywhere outside it. Comparators of mixed strength (one significant, one
  not) are named by kind (`prior methods`) in the strength all of them support,
  and the float's marks carry the rest. The same holds for the legend: a list
  of the rows' conditions is the float's rows restated, and a per-benchmark
  rule for which paper rows were picked goes to the prose, leaving `selected
  rows` (user 2026-12-12「caption要凝练，不要枚举」, on that takeaway:「应该就说
  other model ablation」).

The 1200-char gate is a backstop, not a target. **Aim at ~600**, and treat a
caption within a few characters of the cap as already broken rather than nearly
fine: the next wording fix fails the build. The excess is reliably the same thing — the protocol argument for why
the float is a fair comparison. That argument belongs in the paragraph the float
sits in; the caption keeps only the marks and row terms a reader needs without
leaving the float.

## Cell-level cut classes

When cells have turned into sentences or a number cannot be traced, classify
every cell by [references/cut-classes.md](references/cut-classes.md) (T1–T9)
before cutting.

## Hard stops

- **Grep before deleting a row.** Two ways a row is load-bearing from outside:
  the body cites the table for that specific fact (`… empirical onset-time law
  (Table~\ref{tab:repro})`), or the row is where a threshold used elsewhere is
  *defined* (a `0.40` collapse gate quoted 200 lines later in the appendix).
  `grep -n "tab:<label>"` across `sections/`, then grep the row's distinguishing
  noun.
- **Never delete a protocol fact**: a scoring rule (`exact set match, no partial
  credit`), a denominator rule, a train/dev/test separation, a budget that makes
  a comparison fair (a benchmark's size is `n`).
- **Never hardcode a number in a generator.** Numbers come from the paper's SSOT
  (data files or result pages read mechanically).

## Procedure

1. `head -2` the `.tex`. An `AUTO-GENERATED` header means edit the generator
   and rerun the build; a hand edit is overwritten. The project's paper
   CLAUDE.md lists the hand-authored tables. `grep -l "<name>.tex" <scripts dir>/*.py`
   finds the generator that writes a file; a file no generator writes and the
   CLAUDE.md does not list is a hand-made leftover: give it a generator or
   delete it.
2. Run the hard stops' row grep and read every hit: those are the rows you may
   not delete.
3. Classify every cell T1–T9. Prefer deleting a clause over rewriting a cell.
4. Rewrite the caption from the three-way test above.
5. Compile, and require all four: `rc=0`, **zero** `Overfull \hbox` in
   `main.log`, the project's caption checker clean, and the **printed type size
   measured**, every table at the same pt and none under 7.5:
   `uv run "${CLAUDE_SKILL_DIR:-$ARIS_REPO/skills/paper-table-craft}/scripts/check_table_font.py" main.pdf`
   exits 0; its last line is the verdict, `OK: …` or `FAIL: …`, which a
   `| tail` still shows (`--table tab:<label>` reads one table through the
   `.aux` beside the PDF, `--figure fig:<label>` one figure).
6. **Sweep the table against itself, its siblings and the prose that reads it.**
   Read the compiled page and check:
   - within the table, at the width it is read: no row label wrapping beside
     one-line cells, no cell past two lines, no table narrower than the page lets it be; one label pattern on one axis, compared rows adjacent,
     shared conditions as blocks; every qualifier in a label says with or
     without; every number traceable (T9); the caption names rows as printed and its
     takeaway's subject is the method;
   - across tables: one benchmark, one spelling; one label for one system; one
     convention per mark (bold = decided); one number format per quantity; a
     benchmark's count printed once, in its appendix protocol paragraph; a row another table already
     prints merged into that table (*A small table … is merged*), and a row
     that stays copying its numbers (*A cell prints its number*);
   - against the prose: the sentences that cite the table name its rows and
     print its quantities the way the table does.

   Run this sweep whenever a table is made from a paragraph or a results row is
   added or renamed.
7. Report what was cut by class and, separately, **what was kept because
   something else cites it**.

## Mechanics live in the project — point, do not copy

| Need | Owner |
|---|---|
| generators, the rounding and mark helpers, which python, build | the project's paper CLAUDE.md |
| caption rules as an executable predicate | the project's caption checker, if it has one |
| `.bib` | read-only: skill `citation-audit`, *Bibliography is read-only* |
| co-author annotation macros | they and their notes stay in the source; whether the final strips them is the author's call |
| what the prose may say about a table | skill `paper-prose-tighten` |
| where a float lands, two-column placement | skill `paper-float-compact` |
