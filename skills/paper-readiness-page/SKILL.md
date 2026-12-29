---
name: paper-readiness-page
description: Judge whether a project's results are enough for a paper, method by method, and publish the verdict with the would-be figures and tables as one internal HTML page (an Artifact). Use when the user asks 够发 paper 吗、够不够投、弄个图表 artifact、论文图表预览、贡献是啥发个 artifact、各方向贡献页、"is this enough for a paper", "show me the paper figures", "make a page of our contributions". Also for a contributions page and the working-language draft (写中文稿、升级成中文稿), both this same page. Adds no experiments. Not for print-ready figures (paper-figure, paper-figure-craft), not for claim routing after one experiment (result-to-claim), not for new ideas (genidea).
---

# Paper readiness page

The user wants two things at once: a verdict they can act on, and the paper's floats laid out so they can see the verdict for themselves.

A path that starts with `../` starts from this skill's real directory, `$(readlink -f "<this skill's dir>")`: a sibling skill is not always linked beside this one.

## 1. What to read

- Generated summary tables are the first source. If a generator leaves out runs whose result pages have closed, fix the generator's run list and regenerate; do not hand-copy those cells into the page. Then check every new cell against the run's own result page.
- When the page already exists, update it. What the edit is decides what to read:
  - **A named edit** (the caller says which cell, row, caption or card line to change): change it and every other copy of that number or word on the page, check the changed lines against §4's writing rules, then go to §5. Skip §2 and `references/build-page.md`.
  - **A new float, row or column, or a float laid out anew**: read `references/build-page.md` first.
  - **Readings have landed, or the user asks whether the results are enough**: find the commit that last changed the page (`git log -1 --format=%h -- <page>`), list what changed since in the pages it copies from (`git diff --stat <commit>..HEAD -- <contribution, result and todo pages>`), and re-read those floats, every cell that says "running" (`grep -noE '.{0,80}在做.{0,40}' <page>`), the verdict sentence (§2) and the contributions block.
- Never print the page whole. `python3 "$(readlink -f "<this skill's dir>")/scripts/check_page.py" --floats <page>` lists every heading, card and float: line range, id, length against its limit, title. Read only the ranges the step above names, `sed -n '<a>,<b>p' <page> | sed -E 's#base64,[A-Za-z0-9+/=]+#base64,…#g'`. Edit with exact-string replacements that assert one match.

## 2. The verdict

Read `references/verdict.md` before writing or changing the verdict sentence, a weakness or the gaps table: on a new page, when the user asks whether the results are enough, and when a landed reading may move the verdict. It says which pages to read first and what counts as a contribution.

## 3. The look

These hold for every edit:

- Our method is marked by background, never by text colour.
- Print no pointer to a project file anywhere on the page: no source line under a float ("data: page, table", "text: idea.md, section X"), no file name in a caption, lede or card ("the wording is in idea.md"). The result page and table a float copies from go in an HTML comment beside it, so a later edit can find them.
- Follow the project's own `docs/html/CLAUDE.md` (title prefix, where the file lives, the URL registry, which accounts may publish).

## 4. The page

Before building the page, adding a section, or adding the working-language draft to it, read `references/build-page.md`: the reference page and its colours, the order of the page, what each float and the draft hold, the widths and the CSS. Number the floats in page order. Where the project's paper rules build this page from a float source the paper's own draft also reads, edit that source and rebuild.

0. Contributions, stated outright under the title, before any float: one card per contribution, and one card of what is not a contribution (a baseline comparison that only gives the starting point, a part prior work already has). The user must be able to answer "what is the contribution" from this block alone.
   - A card is at most 300 characters, its title and all its text counted together (write it to about 270), and a heading anywhere on the page, the verdict title included, at most 80 (user ruling 2026-12-24). Over the limit, cut; do not split the text into more bullets or more cards.
   - The title names the contribution, without baselines or readings. The body is the method in a sentence or two, the one reading that carries it (or "no reading yet") and its weakest point, each pointing at the float that holds the numbers.
   - A new reading goes into a float. The card changes only when the reading that carries it or its weakest point changes, and then a sentence is replaced, never added. Other judges, robustness checks, ablations, how a gap splits and what was compared post hoc stay in the floats and on the result pages.
   - Copy each card from the project's contribution page. What may be changed there without asking (a new reading under an existing statement, a qualifier a reading forces) and what stays the user's: `../research-paper-writing/references/contribution-list.md`. Where the project has no contribution page yet, draft the cards from the idea pages (what counts as a contribution: `references/verdict.md`) and say in the caption that the wording is the user's to settle, unless the project's rules leave it to you.
0. Overview figure, the paper's Figure 1. Before drawing or redrawing it, read `references/overview-figure.md`.

Writing rules, checked line by line before publishing:

- Every heading states the finding with our method as its subject.
- A heading that says "every", "all" or "each" is checked against the empty cells; restate it as "every cell that ran" when cells are empty.
- Print only numbers that appear on a result page. Differences, ratios and percentages derived from them may set a bar's length but are not printed.
- Each caption is the bold sentence plus one or two short sentences: the scope limit and the marks. A float has at most one note besides it. Title, note and caption together are at most 200 characters, the table and the drawing not counted, and a table cell at most 120 (user ruling 2026-12-24). Write to about 180, so the next small edit still fits, and count with `check_page.py --floats` before the full check. What does not fit goes into the row's small type or the column header when the table cannot be read without it, and otherwise stays on the result page: numbers the float already shows, metric definitions, how each baseline was adapted, run details, works left out of the table. A protocol detail that no result page holds goes into the HTML comment beside the float. A caption names a panel by what it measures, never *left* or *right*: on a phone the panels stack, and *right* becomes *below*.
- Cutting a caption or a cell keeps what goes against our method: a comparison we lose or tie, and a direction that was not significant, stay in a few words.
- Tables follow `paper-table-craft` (call it as a skill, or read `../paper-table-craft/SKILL.md`) on p values (none in a cell, a header or a caption), intervals and significance marks. A card's sentence may give the p of a difference that is not significant.
- A cell that says "running" is checked against the result page and the ledger before each republish; a reading that has landed replaces it, including one that goes against the earlier ones.
- Every float carries a conclusion a reviewer would not take for granted. A float whose conclusion is trivial (seeing the rendered output beats the same follow-up without it) is dropped; the design-choice table keeps its one-line verdict.
- Name the method and its variants in plain words that say what they do; the project's internal shorthand ("two-stage loop", "three-way composite") is replaced on the page, and so is a name a reader cannot expand into what it does ("call tolerance", "pad the shim", "won back"), and so is a one-word verb for the outcome of the project's own gate ("accepted", "taken in": say what was tested against what and that the new version replaced the old), and a variant's name is defined where it first appears by what each call carries. An arm that differs in context says which earlier messages it keeps and whether images from earlier rounds stay in them ("full history": every earlier answer, error and follow-up with that version's frames). A rename the user asks for also goes into the contribution and idea pages, not into dated ledgers.
- Test names are copied from the design page of that run, not inferred from the kind of measure.
- Each claim keeps its scope limits from the contribution page: not detected is not equal; one base, one split, part of a split.
- Main results (the overview figure's result panels and the main tables) are on the test split (user ruling 2026-12-08). Readings on the split the design was chosen on go into one ablation table whose title says it is that split. The main table's caption names what was seen before the design was fixed: a benchmark with no split, and any test reading read before the choice.

## 5. Ship

- Write the file in the project's HTML folder at its final path and run `python3 "$(readlink -f "<this skill's dir>")/scripts/check_page.py" <page>`. It checks the layout from 320 to 1920px and in the dark theme, and §4's lengths. Fix what it reports; its last line is the verdict. For an edit add `--base <the commit before it>` (`HEAD` while it is uncommitted): only what the edit added fails the page, and one line, `N problems already in …`, lists the older problems by kind. Fix those on a float you edited in the same commit; for the others see that an open item of the todo ledger covers them, and add one if none does. They do not go in the reply.
- To look at a float, run the script with `--shot <id>`: it saves that float at desktop and phone width and in the dark theme, and prints the paths; with `--base` as well, the check then runs too. In a figure's pictures, check the legend and the marks in both themes.
- For a wrap, an overflow or a narrow column it reports, and for how wide the page is, how a table stacks on a phone and what the contents rail holds, read `references/build-page.md`, *Layout*.
- Commit the page with a pathspec. If the project has `docs/html/publish.json`, publish with the publish-html skill: it sends each changed page to its registered URL, and a new page is first given an entry there with a null URL. Otherwise publish from that file, add the URL to the project's registry, and commit again. Republish to the same URL on later edits.
- Reply in chat. After an edit: what changed, and the link. After a judgment: `references/verdict.md`, last paragraph.
