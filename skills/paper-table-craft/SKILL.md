---
name: paper-table-craft
description: "What belongs in a paper table — a cell is a value, never a sentence; a caption opens with the takeaway, then is the table's own legend, never a glossary or a restatement of its rows. Carries the user's table rulings that hold for every paper (no CIs or p-values, no Δ column beside both compared levels, caption above, no n column, every printed number traceable), the cut classes for a table that has grown prose, and the rule for how many result numbers the prose may print (one or two per sentence, four pairs per paragraph). Use when the user says 正文写几个数, 数字太多, 表太啰嗦, 删减表格, 这个表怎么写, caption 太长, caption 在枚举, 表里能不能写 CI, 这行要不要留, 加一列, 表不一致, 乱七八糟, 行名不统一, 这个数哪来的, 行名看不懂, 一格好几行, 表里有空行, 行名折行, 表太窄, 浪费左右空间, 'trim this table', 'what goes in the caption', 'the rows are inconsistent', when table cells have turned into sentences, and right after a table is made from a paragraph or a row is added or renamed (step 6's sweep). Not for building the table (the project's paper CLAUDE.md)."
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

They hold for a table in the paper and on an HTML page alike; an HTML page's widths (the table fits the screen, nothing scrolls sideways) are `paper-readiness-page`'s.

| Ruling | Date | Note |
|---|---|---|
| **No confidence intervals in any table.** No `95% CI` column, no `[lo, hi]` in a Δ cell, none in the caption either. | 2026-08-01 | The intervals stay in the SSOT. How the prose words significance: `../shared-references/manuscript-craft.md` §2, Experiments. |
| **A table that prints both compared levels carries no Δ column or Δ row.** Same-row pair (`Baseline | Ours`) or same-block pair (`Native` / `\method`) — the reader subtracts. Keep a difference cell only when the comparator's own level is *not* printed there, or when the cell is an interaction rather than a printed pair. | 2026-08-23 | A bold-if-significant mark riding on the difference cell dies with it. Delete the caption's `$\Delta$ =` sentence and its `bold marks ... excludes zero` sentence too — including the parent float's caption when the table is split into subtables. Working mirrors of the table (`.md` next to the generator) may keep printing Δ. |
| **No p-values.** Not computed, not reported, not transcribed from an older result page. A significant difference is a mark beside the value (such as `†`), and the caption says what the mark compares and names the test. | 2026-07-30 | Significance reads off the paired interval and nothing else. |
| **An edit asked for a table leaves the prose.** When the author asks only to drop a table's column or row, a prose sentence reading that comparison stays as long as another table still prints the numbers, even a sentence where ours is slightly lower and unresolved. Fix only what the edit breaks (a `\ref` to a column that is gone); to delete such a sentence, propose it in the reply and wait. | 2026-11-15 | User, after an agent dropped a sentence with the table's column: 「同样的数在 Table 1 还在, 为啥不能留.」 The sentence went back as it was. |
| **Caption above the tabular** — `\caption`+`\label` before `\begin{tabular}`. A figure's caption goes below the `\includegraphics`, an algorithm's at its top. | 2026-08-05 | An instruction to move captions below was once withdrawn the same day, after every float had been changed (「弄错了,之前是对的,caption 在表上方」); if asked again, say this first, then act. |
| **Caption carries no numbers, no pointer at another float.** Banned: `\ref{}`, `\S`, Appendix, `Table~`, `Figure~`, "the text". 1200 chars hard cap. | — | Enforce it, do not remember it: `paper-compile`'s `scripts/check_tex.py` checks generated and hand-written captions alike for the pointers, the cap and a number in the bold takeaway. A number in a name (`Model-2B`, a version) is not one. The legend after the takeaway is read by eye. |
| **A fired caption gate means rewrite the caption whole**, and so does any trim of a caption. Never raise the cap, never patch the tail, never edit it in place. | — | Captions bloat by accretion. |
| **`n` is not a column and not a row.** A group size is bookkeeping, not a value a reader compares down; a table whose rows are subsets prints the accuracies alone. The caption says what the groups *are*; the prose says the shape (`a small group`, `the in-domain majority`); the counts stay in the working mirror and the result page. A count column under another name (`Events`, a `(1312)` in a header) is still a count column. | 2026-09-09 | User: 「不要汇报 n」, and the same day for every table: 「也一起撤了」. A subset is named by its row label, not counted. |
| **Every accuracy, recall, coverage and success cell prints at one decimal, in every table.** Rounded half-up from the *exact ratio*, never from a score already stored at two decimals. | 2026-09-09 | Re-rounding a stored score whose hundredths digit is 5 goes wrong (63.25 is 494/781 = 63.252 → 63.3), so the cell is printed from its count and denominator by the project's one rounding helper. Bold / underline tie on the printed one-decimal value. Non-score quantities (a token ratio, seconds) are outside this rule. |
| **A score on a 0–1 scale prints as a percentage.** An accuracy, balanced accuracy, F1, recall, rate or any other proportion is written times 100 at the one decimal of the row above (`0.51` → `51.0`), in tables, figure labels, prose and HTML pages alike, including a prior work's row whose own paper prints it on 0–1. | 2026-12-08 | User: 「0.51 这种尽量换成百分率」; the same day, on an HTML page: 「可以换成百分比吗, 看起来多一点」. The header carries the `%` under the unit ruling below. Multiply the exact stored value, then round once. A number that is not a proportion stays as it is: a correlation, a p-value, a cost, a ratio of two quantities. |
| **A small table whose columns another table already has is merged into that table**, as rows (in a block of their own when they share a condition), not printed beside it. Its reprinted rows (the base, our method) are dropped, since the host table prints them already; the prose points at the host table. | 2026-11-20 | User: 「记住 并进去是好的」. Under a frozen float numbering, merge only tables whose numbers nothing frozen cites. |
| **A cell prints its number, never a pointer at another table.** When a row stays printed and another table already prints the same reading, copy the number into the cell (both copies read from the same result page, so nothing becomes a second authority); a cell never says `see Table N`. The bold and underline ranks of that column are redone with the copied cells in. | 2026-12-09 | User, on a table whose test-set cells read 「见表 2」「见表 3」: 「为啥不复制呢, 这样不是更困难吗」. The merge ruling above drops whole reprinted rows; this one is for a row that stays. |
| **A table whose one value column takes two or three labels is prose.** A list of comparisons, settings or variants with a categorical column (which test, which split, which server) is read down and found to repeat one label on most rows; printed as a table, the few distinct labels read as a menu picked row by row. The labels are not picked row by row: a rule assigns them (paired data gets one test, unpaired data another), and a table of rows has no place to print the rule. State the rule instead. Delete the table and write one sentence per label, each opening with the property that decides the label (`Every other paired comparison runs <test A> ...`, `Comparisons without pairs run <test B> ...`), its rows listed inside the sentence. | 2026-11-23 | User: 「每个配对检验都不一样是好事吗」, then 「这是有逻辑的」: the choices follow a logic, and the paper prints the logic, not the list. If no rule can be named for why the rows differ, that is a finding for the author, not something to word around. Keep every row's fact (unit, quantity) in its sentence; delete the generator function and the caption entry with the table; under a frozen float numbering, delete only a table whose removal moves no frozen number. A table whose rows differ in several columns stays a table. |
| **A benchmark's question or episode count is not a column header.** Delete the `(n)` sub-header row under the benchmark columns: the body names each benchmark's denominator once, in Settings, and that is the paper's one printing. Fold a qualifier that changes how the column is *read* (`0--10 d`, `5-class`, a subtask or split name) into the title line. | 2026-08-23 | User: 不要写 (⟨n⟩) (⟨n⟩) 这些数字, 正文里写一次就够了. This is the prose-facing half of step 6's *count printed once*. |
| **A unit goes in the column header, not in the caption or the cells.** `Bench-A (s)`, `Bench-B (s)`, `Memory (GB)`; the cells are bare numbers. When every column shares one unit, each header still carries it. Under a header cell spanning several columns, the unit goes once in the span (`Bench-A (%)` over `abstract`, `detailed`), not on every column under it: repeated, it widens each column, and on an HTML page the headers wrap and the columns close up. A span over one column keeps the unit on whichever of its two lines stays narrower; a column whose unit differs from its span's (`IR (%)` beside `Med. CD`) carries its own. | 2026-11-21 | User: 「单位应该尽量写到列上面」. The caption keeps what is measured (`median time per call`) and drops the unit word. A column whose rows differ in unit (a limit in seconds on some rows, in solver iterations on others) keeps the unit in the cell. Percent scores need no `(%)` when the paper's tables print them bare throughout. |
| **One table, one naming pattern; the rows a sentence compares sit together.** Row labels in a table share one grammar (`<data>, <qualifier>, <qualifier>`, not `X, held-out split` beside `Y on the held-out split`) and name every row on one axis: all by training data, or all by system. The method's row keeps the method's name, and the legend says what it is on the table's axis (`<Method>'s <model>: trained on all of its data`). The rows one sentence compares are adjacent. A condition several rows share opens a block (`\midrule`); it is not a suffix repeated on rows scattered through the table. A system that appears in two tables carries the same label in both, defined once in the generator. Where a frozen table already prints a label, the others follow its pattern. The caption names a row by its printed label, never by a third name (`the N,000-step <model>` for a row printed `…, Nk steps`). In a comparison of systems, a row is named by the method with its base model (and how it acts: calls primitives, writes code, no LLM) after it on the same line, never on a line of its own, and within a block the rows on one base model sit next to each other. | 2026-11-23, 2026-12-07 | User: 「这一坨乱七八糟的为啥都不一致」. 2026-12-07, on a page's leaderboard table: 「这么写太浪费行了, 你就不能放到同一行」「同样模型的相邻行, 不然看晕了」. |
| **A number of more than four digits prints in `k`, and one quantity keeps one number format in every table and in the prose.** From 10,000 up, drop the last three digits and round (`178,552` → `179k`); this holds for tables, figure labels, hover titles and HTML pages alike. A count printed `284k` in one table is not `284,113` in the table beside it or `6,000 steps` in the paragraph that reads it. A column never mixes formats (`15k` beside `27,182`): a four-digit value in a column of `k` cells prints with one decimal (`9,671` → `9.7k`), and the exact value stays in the result page. A `k` cell is a number: it right-aligns like any other. | 2026-11-23, 2026-12-07 | User: 「用 k 来表示, 省略 3 位数后面的」; for the prose, 「散文里最好也写 <N>k」, then 「可以, 改」; the threshold, 2026-12-07: 「超过 4 位数的要用 k」. |
| **A table's printed type size is measured, never scaled into place.** The floor is the figures' floor, 7.5 pt. | — | `\resizebox{\textwidth}{!}` sets the type size by an accident of the table's own width, magnifying one table past the body text and shrinking the next. Measured by `scripts/check_table_font.py`, which `paper-compile`'s gates run on every build (step 5). Fix an overflowing table by the gutter (`\tabcolsep`) or by structure; in a two-column venue, by `table*` before squeezing a wide table into a column. |
| **One owner per mark.** Bold, underline, the zero convention and any difference cell come from one helper the generators share. | — | Reimplemented per generator, the zero convention drifts (`0.00`, `+0.00`, `\pm0.00`) and a reader comparing two tables reads one mark as two. |
| **An empty result cell prints `--`, and the legend reads `--: not reported`.** Never `not run`, `not evaluated`, or `not run or not reported`. One wording covers both a cell we did not run and a cell a cited paper did not report. | 2026-11-16 | User: 「那个"-"别叫 not run，叫 not reported」. Fix it in the caption generator and sweep every table that uses `--`. A cell that cannot exist in its row (a memory figure for a method that keeps no cache) keeps its own legend, `--: not applicable`. |
| **Mark the first and second place in every result column of a comparison table.** Bold the best printed value, underline the second; ties share the mark; the direction follows the column (higher success, lower time). A column with fewer than three values carries no marks. | 2026-12-05 | User: 「标出第一和第二」. The marks come from the shared helper (*One owner per mark*). |
| **The marks rank only cells that differ in what the table studies.** Where every block or every row pair holds one base model and the table asks what one component changes, rank within each block, or within each pair of columns (with / without the component) on one row, where only the better cell of the pair is bold. A column ranked across base models marks which model is strongest, which the table does not study. A column whose cells were not scored alike (two judges, two protocols) is left unranked; the caption says so and marks the odd cells. | 2026-12-12 | The user approved the fix (「11. 改」). |
| **Systems that run on a closed model sit in a block of their own, in every comparison table.** Classify by the method's base model: a row is closed when a model it calls at inference (policy, planner, verifier, code writer) is reachable only through a proprietary API or is built on a closed base; a method trained on an open-weight base is open whether or not its trained weights were released, and a method that calls no LLM is open; a system whose base is not stated and whose weights are not released is closed. The closed rows form their own block on top (`\midrule`, block head `Closed`), above the open block and then our runs, our method the last row; the row label names the model, and first / second are marked among the open rows and ours only; the closed block carries no marks. This holds for the paper's tables and internal pages; an outward-facing project or leaderboard page ranks a closed row the method beats with the rest (`paper-website`, rule 9). Classify each row from its paper's own statement of the model it calls, never from the system's name; a row that statement cannot settle is asked about, not guessed. | 2026-12-05 | User: 「每个表闭源的单独列」, then 「按方法本身该算开源吧 看 base model」. A method meant to run on local open models is compared first against the open rows; a closed row printed among them hides that its lead needs a paid API. User 2026-12-09, on a table whose closed rows carried bold and underline: 「第一第二应该开源单独比」. |
| **A comparison table keeps, per benchmark, the best closed row, the first and second open rows, and ours with the controls its claim is made against.** Closed models' plain one-shot rows are left out wherever the closed block has agent rows on that benchmark: they are many and match no row fairly; a benchmark whose paper reports only one-shot rows keeps them. Single-shot starting points, reproductions of other methods and our other variants stay on the result page. | 2026-12-08 | User: 「不要这么大」「保留开源第一第二」; on the closed one-shot rows: 「把这些隐藏了吧? 因为太多了而且也不是公平」. |
| **A model a borrowed source lists both with and without thinking prints once, with thinking.** When a leaderboard or a cited paper reports one model under both settings, the comparison table keeps the thinking row and drops the other; the label still says `thinking`. That rule for which rows were picked is said in the prose beside the table, not in the caption. Hide the dropped rows in the generator with a note on how to restore them. | 2026-12-12 | User, on a table listing three models each with and without thinking: 「有思考的话就撤了不开思考的」. |
| **A system × benchmark matrix is for rows measured on most of its columns.** Borrowed rows usually report one benchmark each; stacked into one matrix they leave the table mostly `--`, and deleting rows does not lower that share. When most rows fill one column group, segment the table by benchmark instead: one segment per benchmark with only its own columns, each segment split into the closed / open / our-runs blocks and marked as the rows above say (the open rows and ours ranked together, the closed block unmarked), and in each segment only the rows a sentence reads (those *A comparison table keeps …* names, and each competing paper's own method). Where the benchmarks produce different kinds of output (video and 3D, say), so that each borrowed row has readings in one kind's columns only, set one table per kind instead, each holding only the rows with a reading in its columns, with the same blocks, ranking and caption parts. Keep the full lists in the result page. A matrix stays a matrix when most of its rows are our same-protocol runs. | 2026-12-05, 2026-12-08 | User: 「这空的也太多了」, then 「改.」 to the segmented form. 2026-12-08, on one table whose prior-work rows were mostly dashes: 「拆两个吧, 一个 3d 一个 video.」. Filling the gaps by running others' systems on every benchmark changes no decision and is not the fix. |
| **Every cell in a comparison table is on the same protocol.** A number borrowed from another paper is marked (`*` or `†`, with its citation) and sits where the project's rule puts it (for example only in a `base` cell, or in its own block ranked per the project's tables CLAUDE.md); a paired difference only between same-protocol measured cells. | — | A collapsed arm is never rescued by reading it under another protocol: fix its generation path; a reading taken another way is a diagnostic and stays out of the table (user 2026-07-20「邪教/作弊」). A mark carried over from another paper's table gets only the gloss that paper prints, found there word for word, and the benchmark's own terms keep its wording. |
| **A row or column is printed only if a sentence reads it.** Before printing a row or a column, name the sentence (the caption's opening, or the prose that cites the table) it is evidence for. One no sentence reads does not stay as it is. If its numbers favor the method, add the sentence that reads it ("On <benchmark>, it also outperforms <baseline>"), in the strength the test supports (user, same day: 「没有句子读, 对我们有利的, 我们可以加句子」). If they favor neither side (a count, a derived quantity), delete it, together with its caption legend item and any pointer that named it. The cut is a whole row or a whole column: while a row and a column both stay, the cell where they meet stays printed, read or not; never blank a single cell to `--` (user, same day: 「如果列/行在的话, 不要单独删格子」). A setup or protocol table keeps the rows that define the setup a claim is about; a quantity derived from two other rows is not one of them. | 2026-11-21 | User: 「表/图 里的, 不支持论点的也要删」. This is the table form of the prose rule that every reported number supports a stated point; `paper-figure-craft` carries the figure form. Delete in the generator's row selection; a row whose numbers weigh against a claim goes to the author, not to the cut. |
| **Every printed number can be traced by the reader.** A cell, a header or a caption prints no number whose origin the paper does not give. A value solved from another quantity (a fraction, a threshold or a step count computed so that two sets come out the same size) is printed as the rule that fixes it (`as many as the kept frames`), not as the value the rule produced. A setting the authors chose keeps its value, and one sentence of the prose beside the table gives its reason or its source. A cell holds one number: `412 of 1,000` becomes the number the column is about, and the column goes when no sentence reads it; never an `a / b` or `baseline → method` pair, and no column for the metric, the source or whether the setting matches ours. Two numbers of one benchmark (two sub-scores, two languages, two phrasings) take a column each under one header cell that spans them and names the benchmark; only the primary metric is printed, never a side rate (how often the program ran) paired into its cell. Digits follow the neighbours (`31.4%`, not `31.40%`, beside one-decimal cells). | 2026-11-27, 2026-12-07, 2026-12-08, 2026-12-12 | User: 「就不知道哪来的这个数」「不要出现这种乱七八糟的数字」. On cells written `baseline → method` beside metric and same-setting columns, 2026-12-07: 「分数不能这么写」; on a side rate paired into a cell, 2026-12-08: 「跑通 也不汇报了」; on two numbers in one cell, 2026-12-12: 「不要 Exec. / Uni3D 一列塞两个, 宁可分两列」「别的 / 竖杠的也拆」. Cut class T9; the review side is flag 8 of `../shared-references/review-float-map.md`. Rounding a solved value does not fix it: the reader still cannot tell where it comes from. |
| **A row label says of each qualifier whether the row has it.** After `without X`, a bare `, Y` reads either way: the row lacks Y too, or it has Y. Write the preposition on every qualifier (`w/o X, w/ Y`), or put the one the row has first (`Y labels, collected w/o X`). | 2026-11-27 | User: 「很奇怪到底是有还是没有」. `w/` and `w/o` are fine in a label and shorter than the words. A label a frozen table already prints stays there; the tables still open take the clear form. |
| **A row label prints on one line when the rest of its row does, and no cell prints past two lines.** A label that wraps beside one-line number cells leaves an empty line across every column of its row. Measure it where it is read: the compiled PDF for a paper; on an HTML page, `paper-readiness-page` owns the widths and its check measures them. In a LaTeX table the label column is `l`, never `p{…}`: a label too long for the page then shows as the `Overfull \hbox` step 5 refuses, instead of wrapping silently. To make it fit: name a model by its short name, in the spelling the table's other rows use (`Gemini-3-flash-preview` → `Gemini 3 Flash`); shorten the spelling, never a part that says what the model is: an active-parameter tag (`-A17B`) stays, since without it the reader takes a mixture-of-experts model for a dense one; drop a qualifier the block head or the prose beside the table already states (`closed`, `via API`, a reasoning-effort setting); a system that appears in two tables is shortened in both. A short label that still wraps while the page has spare width on either side means the table is too narrow, not the label too long: widen the table (in a two-column paper, `table*`). A cell past two lines is a sentence (T1): keep the system's name and the one qualifier that sets the row apart from its neighbours (`w/ pointing`, `revised tool`), and say the rest once, in the caption legend, or in the block head when the whole block shares it. Anti-example, a row label that printed on seven lines: `<Method> (zero-shot, <Model>) — <component> is the version <Model-B> revised offline, plus a hand-written <Model> step that feeds <component-C>; the planner and the executors both go through it`. A number cell never wraps. | 2026-12-09, 2026-12-12 | User: 「表里的不应该超过两行」. 2026-12-12, on a full-width table whose `<System> (Gemini-3-flash-preview)` label wrapped in a `p{}` column: 「不应该有这种空行」「可以简写」; then, on `<Model>-397B-A17B` shortened to `<Model>-397B`: 「A17B 不能少。不然以为是dense。」 |
| **A full-width table spans the text width.** A `table*` whose natural width falls short of `\textwidth` packs its columns into the middle and leaves both margins empty: widen every column gap by the same amount until the rules meet both text edges. Never shrink `\tabcolsep` below the default where the page has room, and keep the type size every table shares. In LaTeX: set the tabular once in a box to measure it, add `(\textwidth` − its width`)/(2 ×` columns`)` to `\tabcolsep`, and repeat until it meets `\textwidth` (a header spanning columns that was wider than them absorbs part of each step); then set it. Not `tabular*` with `\extracolsep{\fill}` when rows are tinted: colortbl leaves the stretch glue untinted and cuts each tinted row into pieces. No `@{}` at the outer edges either: colortbl tints the outer padding anyway, so the tint overhangs the rules, and a block head in `\multicolumn{n}{l}` sits indented past the row labels. A table in one column keeps its natural width. | 2026-12-12 | User, on a ten-column ablation `table*` set at `\tabcolsep` 1.7pt across two thirds of the text width: 「为啥不弄大一点，列距离小 明明有空间」. |
| **A row or column is named by the field's usual word for the quantity.** `Training steps`, `Training duration`, `Batch size`, `Learning rate`; not a word the author reached for (`Length` over a cell reading `4 epochs`). When the cells of one row differ in unit (epochs in one column, steps in another), the name is the quantity both measure. | 2026-11-27 | User: 「一般不叫 length 把」. Where a sibling table already names the quantity, use its name. |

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
  a comparison fair.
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
   `python3 "${CLAUDE_SKILL_DIR:-$ARIS_REPO/skills/paper-table-craft}/scripts/check_table_font.py" main.pdf`
   exits 0; its last line is the verdict, `OK: …` or `FAIL: …`, which a
   `| tail` still shows (needs pymupdf; `--table tab:<label>` reads one table
   through the `.aux` beside the PDF).
6. **Sweep the table against itself, its siblings and the prose that reads it.**
   Read the compiled page and check:
   - within the table, at the width it is read: no row label wrapping beside
     one-line cells, no cell past two lines, no table narrower than the page lets it be; one label pattern on one axis, compared rows adjacent,
     shared conditions as blocks; every qualifier in a label says with or
     without; every number traceable (T9); the caption names rows as printed and its
     takeaway's subject is the method;
   - across tables: one benchmark, one spelling; one label for one system; one
     convention per mark (bold = decided); one number format per quantity; a
     benchmark's count printed once, in Settings; a row another table already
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
| what the prose may say about a table | skill `paper-prose-tighten`; how many numbers it prints: *Result numbers in the prose*, above |
| where a float lands, two-column placement | skill `paper-float-compact` |
