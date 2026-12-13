---
name: research-paper-writing
description: Structure an ML/CV paper's Introduction, write its Method and Experiments sections, and plan, draw and polish its figures (Figure 1 / teaser / showcase, overview, result figures), from Peng Sida's writing notes (technical challenge = limitation + reason, claim-evidence alignment) and from the patterns of 60 CVPR/ICCV/NeurIPS award papers (exemplar bank, style and figure checkers). Use when planning the introduction's paragraph structure, drafting or revising the Method or Experiments, choosing or redesigning a figure, or distinguishing the paper from its closest prior work. Never for the title, Abstract or contribution list (the authors write those), nor Related Work, Conclusion, rebuttals or proofreading.
---
# Research Paper Writing

## Scope in this fork (user ruling 2026-11-01)

Use this skill **only** for five things:

1. **Introduction structure**: the paragraph plan, the order of motivation, gap / technical challenge, insight and
   results, and how each paragraph opens. Not the contribution list.
2. **The Experiments section**: setup, results per benchmark, ablations, analysis.
3. **Figures**: the figure plan, Figure 1 / teaser / showcase choice, overview and result figures, captions.
4. **Distinguishing the paper from its closest prior work** (user ruling 2026-11-15): the two or three sentences,
   in the Introduction's gap paragraph or in Related Work, that introduce a close paper and say what it leaves
   undone; and what to check in that paper beyond its mechanism (released code and weights, proprietary
   models, evaluation on its own training tasks). `references/distinguish-prior-work.md`. The rest of Related
   Work stays out of scope.
5. **The Method section** (user ruling 2026-11-16): `references/method.md`, under the author rulings in
   `../shared-references/manuscript-craft.md` §2 (Method).

Never draft or rewrite the **title, Abstract or contribution list**: the authors write those themselves, and an
agent only transcribes them verbatim. When the authors ask for a whole title, Abstract or contribution list by
name, write it as a Markdown draft beside the paper, never into its source, following `references/abstract.md`
and `../shared-references/manuscript-craft.md` §2 (user 2026-11-16; Title: an established term plus a hot one, user 2026-12-09); once the authors' version is in the source,
delete the draft. When they name one sentence or item and say how to change it, make exactly that change in the
source, leave every other word of it as written, and list the change in the reply (user 2026-11-30). Exceptions
(the user names it, a new reading added under an existing item, a qualifier a new reading forces in the
Abstract or an item), what an item says, and the project's
contribution page: `references/contribution-list.md`. Steps or references below that target the title, Abstract, contributions,
Related Work or Conclusion do not apply. Where this skill conflicts with the project's own paper rules
(its paper `CLAUDE.md`, memory, or the `paper-*` skills), the project wins.

## Checkers

Paths are relative to this skill folder.

1. Run `python3 scripts/check_draft.py <files>` on the introduction and the experiments section (an abstract file is skipped unless `--abstract` is passed; the contribution list is not checked; in experiments it flags sentences with more than two numbers, and paragraphs with more than four number pairs or three sentences in the 'outperforms' frame). Fix every `ERROR`. Each `WARN` means the draft is outside the range of 90% of award papers (connectors, numbers, hedges, boosters, sentence length, runs of short sentences, trailing participial clauses) or shows a known AI-draft habit — revise or justify it in the report. `NOTE`s are information (e.g., the draft promotes the work less than award papers do). `python3 scripts/style_metrics.py <files>` shows every metric with its corpus percentile. A `.tex` file with no `\section` (a table, a figure, a caption fragment) is checked as body text, never against the introduction corpus. On a section that cannot change, compare the output before and after the edit and act only on a message the edit added.
2. If the paper has figures, run `python3 scripts/check_figures.py main.tex`: fix every `ERROR`; each `WARN` (caption length, long first sentence, raster plots, absolute widths, too many floats) is fixed or justified; `NOTE`s list the placeholders still to fill.

## Drafting

Drafting a section from scratch or rewriting a whole section: read [`references/workflow.md`](references/workflow.md) first (Steps 0–8, the report format, the drafting-only rules, what persuades in an award paper). Editing sentences of a finished section needs only Scope, Checkers, Rules and the section's guide below.

## Rules
- Keep the main text self-contained (user 2026-11-11): every main-text argument carries at least one or two pieces of its evidence in the main text itself (a main-text figure or table, or its decisive number with the comparison). The appendix only adds to that evidence, and "see Appendix X" alone supports nothing. The rule and how to fix a claim whose evidence sits only in the appendix: `../shared-references/review-float-map.md`.
- **A figure before a table, a table before prose** (user 2026-11-19, 「能用图表示的就不要用表，能用表表示的就不要用大段的文字」): a conclusion that is a shape (trend, ranking, gap, distribution, breakdown, trade-off) is a figure; exact values across many methods and settings are a table; prose carries the claim, its reason and one or two headline numbers, never a walk through values or parallel items. The test: `../shared-references/manuscript-craft.md` §4.
- **A known name instead of its formula** (user 2026-11-27: 「不要写莫名奇妙的公式, 如果能用著名的检验名称, 说清楚就好了」, then 「也不是禁止用公式, 你要思考, 如果公式更清晰就用, 如果公式不如直接讲著名公式的名字就不用」, then 「不只是 statis, 别的也是, 如果能用著名名字, 也没必要强行写公式」). For every equation, in any section, ask which the reader grasps faster: the equation, or the name the field already has for it. A statistical test, a loss (cross-entropy, the flow-matching loss), an optimizer or schedule (AdamW, linear warmup then cosine decay), an estimator (an exponential moving average, generalized advantage estimation), a metric (IoU, success rate) or an algorithm (farthest point sampling, RANSAC) that has a standard name is written as that name, with a citation where one is customary, plus in words what it is applied to and the values of its settings. Printing its formula with fresh symbols makes the reader re-derive what they already know and suggests the paper defines it. An equation stays where no standard name covers the computation or the name leaves it ambiguous: a quantity the paper defines, a change the paper makes to a standard one (write the name, then only the changed term), a weighting or pooling several sentences would describe less exactly. This is not a formula ban, and it is for the paper only: internal docs may give every formula and how it is computed. The statistics case: `references/experiments.md` E1.
- If a claim cannot be supported by results, weaken or remove the claim.
- **What did not succeed is not written** (user 2026-12-09, 「没成功的不写」, then 「可以先写着吧, 到时候训练不出来再删」): a method component, variant or training step whose line of work the authors have given up on stays out of the draft entirely: no subsection, no contribution item, no Related Work paragraph that exists only to position it. One still being worked on may stay in the draft before it has a positive reading; delete it once the authors decide it will not work.
- Avoid writing style that looks like incremental patching of a naive baseline.
- Keep terminology stable across the full paper.
- No limitations, self-undermining sentences or defensive qualifiers in the Abstract or Introduction.
- **No dashes** in the title, abstract or introduction (author preference): no em dash (—, `---`) and no spaced en dash. Rewrite with a colon, a comma, a short second sentence or parentheses. Numeric ranges (2–3) and hyphenated compounds (image–motion, train–test) are fine. `check_draft.py` reports each dash as an ERROR. Colons are allowed.
- **Name mechanisms, not abstractions.** When the input does not say how a component works (who inspects, what is compared, how something moves), write `[TODO: …]` and ask; do not fill the gap with abstract nouns (“state”, “record”, “inspection”, “protocol”) that sound complete but say nothing.
- **Describe components by their relation**, not as parallel items: what problem each one answers and what the next one fixes (“A keeps …; because A alone lets errors persist across edits, B …”), rather than “A does … . B does … . C does … .”
- Do not end sentences with a participial clause that restates significance (“…, making X possible”, “…, extending Y”, “…, bringing Z”). Award papers do this in ~8% of sentences; AI drafts in 30% or more.

## Files

Load only the guide of the part being written or edited:

| Part | Read |
|---|---|
| Introduction | `references/introduction.md` |
| Distinguishing from the closest prior work | `references/distinguish-prior-work.md` |
| Method | `references/method.md` |
| Experiments, appendix results, table captions | `references/experiments.md` |
| Figures and their captions | `references/figures.md` |
| The user asks whether a paragraph flows or is clear | `references/does-my-writing-flow-source.md`, "The check" |
| Drafting or rewriting a whole section | `references/workflow.md`, which lists the files each step loads |

Use `python3`. Sources, attribution and licences: `SOURCE.md`, `NOTICE.md`.
