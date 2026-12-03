---
name: paper-readiness-page
description: Judge whether a project's results are enough for a paper, method by method, and publish the verdict with the would-be figures and tables as one internal HTML page (an Artifact). Use when the user asks 够发 paper 吗、够不够投、弄个图表 artifact、论文图表预览、"is this enough for a paper", "show me the paper figures". Reads only the project's result pages and its contribution, novelty and todo pages; adds no experiments. Not for print-ready figures (paper-figure, paper-figure-craft), not for claim routing after one experiment (result-to-claim), not for new ideas (genidea).
---

# Paper readiness page

The user wants two things at once: a verdict they can act on, and the paper's floats laid out so they can see the verdict for themselves. The verdict goes in chat in a few lines; the page carries the evidence.

## 1. Read before judging

- The contribution page (the method statements and their "cannot claim" lists), each method's result pages, the project's novelty pages, and the todo ledger. Find them by the project's rule files first, then `git ls-files | grep -iE '(contribution|idea|todo|novelty)[^/]*\.md$'`.
- A contribution is a method that works, never a finding (same rule as genidea). Judge per method: which setting, against which baseline, which gain is significant, on how many base models and benchmarks, on the test split or only the development split. Analyses sit under the method they support; they never get a row of their own. A method with several steps or design choices is still one row, read for the whole method against its baseline: one step against the stage before it (looking at the render against error feedback alone), or one variant against another (no history against full history), is an analysis and goes in a design-choice table under the verdict.
- Generated summary tables are the first source. If a generator leaves out runs whose result pages have closed, fix the generator's run list and regenerate; do not hand-copy those cells into the page. Then check every new cell against the run's own result page.

## 2. The verdict

- One sentence: which method can carry the paper, and what the others are (parts of it, or appendix material).
- The weaknesses a reviewer will hit first, at most three, each tied to a reading: novelty that lives in design choices rather than in the idea itself; a benchmark where the main comparison is not detected; base-model or benchmark coverage that stops short (for example the strongest base on one benchmark only); an external baseline run on part of a split; one chain or one seed per item; cost.
- The gaps are empty cells in tables the project already has, never a new setting. For each gap read its ledger line and say its state as written there: open, claimed and running, design only, or shelved with the recorded reason. Do not present a shelved cell as the next step without its reason.
- Before naming a deadline, read it from the project's venue note.

## 3. Find the reference page's look

- The user often points at an earlier figures page. An Artifact made by another account cannot be read from the session; look for its local source instead: grep the URL in the sibling repositories' HTML registries (`publish.json`, or the URL list in `docs/html/CLAUDE.md`), then read that file's style block and structure.
- Keep its chrome: page tokens, paper-white float cards set in the paper's serif, a role colour for our method (one accent) against greys for baselines, and per float a bold one-sentence caption, the test used and the scope limit. Print no source line under a float ("data: page, table"): it is clutter to the reader, even where the reference page has one. The result page and table a float copies from go in an HTML comment beside it, so a later edit can find them.
- Keep its content too. List the reference page's sections before writing and give each one a counterpart; a section left out is named in the reply with the reason (no data for it yet). The section most easily dropped is the related-work table at the top.
- Follow the project's own `docs/html/CLAUDE.md` (title prefix, where the file lives, the URL registry, which accounts may publish). If that file is a copy from another repository (its prefix or URL list names another project), correct those lines in the same commit as the page.
- If the project is not at the paper-writing stage yet, keep labels and captions in its working language; no TeX, no English row names.

## 4. The page

Order: header (status pill saying it is an internal preview, the verdict as the title; no lede, and no notation or glossary paragraph collecting definitions: a term is defined where it first appears), then the overview figure, then one section per float.

0. Overview figure, the paper's Figure 1: the main contribution as a method that wins, drawn so a reader gets it before any table. The floats below are its evidence.
   - Top band: the method as one pipeline of titled stage cards, in the phases a reader would name (generate, run, look and revise, submit; or collect, train, deploy). Components are boxes; arrows carry what flows between them, labelled in a word or two. What our method adds is in the accent colour, the parts it reuses unchanged (a frozen model, a renderer, a simulator, an executor) in grey. Boxes name components generically ("the model"); the caption names the models that fill them.
   - Real data where the method consumes or produces it: frames, episode images, the prompt or question quoted verbatim. Take them from one real item in the project's own runs, preferably one where our method fixes what the baseline submitted (the baseline's version and ours, checked against the run's own grader before choosing), and embed them in the page; never draw a mock-up of data the runs have.
   - Draw the baseline only where the difference from it is the contribution itself, as a small inset (for example the history the baseline carries, struck out).
   - Bottom band, left: one tile per benchmark: name, one line on what it asks, one thumbnail from our runs. Right: results for our method, the baseline it is claimed against and the strongest control on every benchmark that ran. Use a radar when there are five or more axes; otherwise draw one small panel per benchmark, each with its own axis from zero. Add the second measure if the claim has one (cost). Our method in the accent, a shared legend.
   - Labels: as few as the structure needs. Delete a label if the figure is still recognisable without it. Hyperparameters, counts and sample sizes go in the caption or stay on the result page.
   - Caption: a bold one-sentence claim with our method as the subject, then one sentence per stage, "the accent marks what our method adds", where the real data comes from, what each result panel plots and the test behind any mark.
   - When the user points at another project's Figure 1, read its source (the float's TeX and the script that draws it) and mirror its layout; name in the reply any part with no counterpart.
1. Verdict: a mark table of methods against development split, test split, bases where it holds, benchmarks where it holds, novelty score; under it the gaps table (cell, what it would let us write, state now).
2. Related work: the prior works' settings and what each compared against. At most eight prior works: the ones the project's novelty pages name as closest or as must-discuss, plus the external pipeline our method is run against; the rest stay on the novelty pages, and the caption says in one clause how the rows were picked. Rows grouped by setting, our method last; two column groups, "setting" (what is produced, who sees the feedback) and "compared against" (one column per control of our method whose conclusion a reviewer would not take for granted; no column for a control with a trivial conclusion, such as seeing the output against not seeing it, nor for whether a paired test was run). Marks ✓ / ◐ (partly; the caption spells out each ◐ next to the work it marks) / ✗ / ? (the notes do not say) / – (not applicable). A cell is filled only from the project's novelty pages and paper notes. Under the table, one paragraph with our method as the subject: what only it has. A precedent it names that is not a row is said to be outside the table.
3. Main figure: the main claim itself, our method against the baseline it is claimed against on every base and benchmark that ran, with the second measure if the claim has one (cost). Not a figure of every arm in protocol order whose conclusion is that the arm given the most information scores highest; that conclusion is trivial (rule below). One panel per benchmark, each with its own axis from zero; values in hover titles, not printed on every point.
4. Paired tests: one row per base and benchmark, the p of our arm against each control, bold where p < 0.05, with each benchmark's test named.
5. Test split, cost-saving variants, the external pipeline baseline, secondary methods, each as its own float: horizontal bars or a compact table.

Writing rules, checked line by line before publishing:

- Every heading states the finding with our method as its subject.
- A heading that says "every", "all" or "each" is checked against the empty cells; restate it as "every cell that ran" when cells are empty.
- Print only numbers that appear on a result page. Differences, ratios and percentages derived from them may set a bar's length but are not printed.
- Each caption is the bold sentence plus one or two short sentences: the test and the scope limit. Numbers the float already shows, metric definitions and run details stay on the result page; a caption that runs to a paragraph is cut, not reflowed.
- Tables report the levels (scores, rates, costs), never p values, neither as a column nor inline in a caption. Significance is a mark beside the value (†), and the caption says what † compares and names each test. The p values stay on the result pages.
- Every float carries a conclusion a reviewer would not take for granted. A float whose conclusion is trivial (seeing the rendered output beats the same follow-up without it) is dropped; the design-choice table keeps its one-line verdict.
- Name the method and its variants in plain words that say what they do; the project's internal shorthand ("two-stage loop", "three-way composite") is replaced on the page, and so is a name a reader cannot expand into what it does ("call tolerance", "pad the shim", "won back"), and a variant's name is defined where it first appears by what each call carries. An arm that differs in context says which earlier messages it keeps and whether images from earlier rounds stay in them ("full history": every earlier answer, error and follow-up with that version's frames). A rename the user asks for also goes into the contribution and idea pages, not into dated ledgers.
- Column names are positive. Under a negated name ("frames removed") a ✓ or ✗ cannot be read; name what is present or measured ("effect of frames measured on its own"), and do the same for arm names used as columns.
- Test names are copied from the design page of that run, not inferred from the kind of measure.
- Each claim keeps its scope limits from the contribution page: not detected is not equal; one base, one split, part of a split.

## 5. Ship

- Write the file in the project's HTML folder at its final path. Extract the script and run `node --check` on it.
- Nothing scrolls sideways at any width: readers in a side pane or on a phone will not drag a scrollbar. No `min-width` on tables, cells or figures and no `overflow-x: auto` wrapper; give each table one header row, so that below 600px every row can stack into labelled lines (thead hidden, each cell's column name in a `data-l` attribute shown by `::before`); a figure scales with `width: 100%`; put two numbers in one cell ("baseline → ours") rather than widen a table. Load the page in a headless browser at 320 to 1300px and check that no element's right edge passes the viewport.
- SVG text and marks take their colour and font from CSS (`.fig text { fill: var(--ink-2); font: … }`, `style="stroke:var(--…)"`), never from a font list interpolated into a double-quoted `style` attribute: its quotes end the attribute, the fill is dropped, and the text falls back to black, which vanishes in dark mode. Check both themes.
- Commit the page with a pathspec, publish it from that file, add the URL to the registry, commit again. Republish to the same URL on later edits.
- Reply in chat: the verdict in a few lines, the link, and the gaps with their ledger state. Say what the page leaves out.
