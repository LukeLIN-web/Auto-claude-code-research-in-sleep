---
name: paper-readiness-page
description: Judge whether a project's results are enough for a paper, method by method, and publish the verdict with the would-be figures and tables as one internal HTML page (an Artifact). Use when the user asks 够发 paper 吗、够不够投、弄个图表 artifact、论文图表预览、贡献是啥发个 artifact、各方向贡献页、"is this enough for a paper", "show me the paper figures", "make a page of our contributions". Also for a contributions page and the working-language draft (写中文稿、升级成中文稿), both this same page. Adds no experiments. Not for print-ready figures (paper-figure, paper-figure-craft), not for claim routing after one experiment (result-to-claim), not for new ideas (genidea).
---

# Paper readiness page

The user wants two things at once: a verdict they can act on, and the paper's floats laid out so they can see the verdict for themselves.

A path that starts with `../` starts from this skill's real directory, `$(readlink -f "<this skill's dir>")`: a sibling skill is not always linked beside this one.

## 1. Read before judging

- The contribution page (the method statements and their "cannot claim" lists), each method's result pages, the project's novelty pages, and the todo ledger. Find them with `python3 "$(readlink -f "<this skill's dir>")/../genidea/scripts/find_pages.py"`, run from the project's checkout: it lists them with the paths the project's rule file names first.
- A contribution is a method that works, never a finding (same rule as genidea). Judge per method: which setting, against which baseline, which gain is significant, on how many base models and benchmarks, on the test split or only the development split. Analyses sit under the method they support; they never get a row of their own. A method with several steps or design choices is still one row, read for the whole method against its baseline: one step against the stage before it (looking at the render against error feedback alone), or one variant against another (no history against full history), is an analysis and goes in a design-choice table under the verdict.
- Generated summary tables are the first source. If a generator leaves out runs whose result pages have closed, fix the generator's run list and regenerate; do not hand-copy those cells into the page. Then check every new cell against the run's own result page.
- When the page already exists, update it, and never read it whole. What the edit is decides what to read:
  - **A named edit** (the caller says which cell, row, caption or card line to change): change it and every other copy of that number or word on the page, check the changed lines against §4's writing rules, then go to §5. Skip §2 and `references/build-page.md`.
  - **A new float, row or column, or a float laid out anew**: read `references/build-page.md` first.
  - **Readings have landed, or the user asks whether the results are enough**: find the commit that last changed the page (`git log -1 --format=%h -- <page>`), list what changed since in the pages it copies from (`git diff --stat <commit>..HEAD -- <contribution, result and todo pages>`), and re-read those floats, every cell that says "running", the verdict sentence and the contributions block.
- A page with embedded images is too large to read whole. List its floats first: `sed -E 's#base64,[A-Za-z0-9+/=]+#base64,…#g' <page> | grep -nE '<h[1-3]|class="kicker|在做' | cut -c1-300`; then read, through the same `sed`, only the line ranges of the floats the step above names. Edit with exact-string replacements that assert one match.

## 2. The verdict

- One sentence: which method can carry the paper, and what the others are (parts of it, or appendix material).
- The weaknesses a reviewer will hit first, at most three, each tied to a reading: novelty that lives in design choices rather than in the idea itself; a benchmark where the main comparison is not detected; base-model or benchmark coverage that stops short (for example the strongest base on one benchmark only); an external baseline run on part of a split; one chain or one seed per item; cost. After each weakness, name the ledger item that would close it and its state, or say none exists and propose one.
- The gaps are empty cells in tables the project already has, never a new setting. For each gap read its ledger line and say its state as written there: open, claimed and running, design only, or shelved with the recorded reason. Do not present a shelved cell as the next step without its reason.
- Before naming a deadline, read it from the project's venue note.

## 3. The look

Before building the page, or adding or re-laying a float, read `references/build-page.md`: the reference page to follow and its colours, each float's rows and columns, the widths and the CSS. These hold for a named edit too:

- Our method is marked by background, never by text colour.
- Print no pointer to a project file anywhere on the page: no source line under a float ("data: page, table", "text: idea.md, section X"), no file name in a caption, lede or card ("the wording is in idea.md"). This holds even where the reference page has such lines or the project's `docs/html/CLAUDE.md` asks for them (correct that line of the project file in the same commit as the page). The result page and table a float copies from go in an HTML comment beside it, so a later edit can find them.
- Follow the project's own `docs/html/CLAUDE.md` (title prefix, where the file lives, the URL registry, which accounts may publish).

## 4. The page

Order: header (status pill saying it is an internal preview, the verdict as the title; no lede, and no notation or glossary paragraph collecting definitions: a term is defined where it first appears), then the overview figure, then one section per float.

0. Contributions, stated outright under the title, before any float: one card per contribution, and one card of what is not a contribution (a baseline comparison that only gives the starting point, a part prior work already has). The user must be able to answer "what is the contribution" from this block alone.
   - A card is at most 300 characters, its title and all its text counted together, and a heading anywhere on the page, the verdict title included, at most 80 (user ruling 2026-12-24, on a card that had grown to 28 bullets, each inside the per-paragraph limit). Over the limit, cut; do not split the text into more bullets or more cards.
   - The title names the contribution, without baselines or readings. The body is the method in a sentence or two, the one reading that carries it (or "no reading yet") and its weakest point, each pointing at the float that holds the numbers.
   - A new reading goes into a float. The card changes only when the reading that carries it or its weakest point changes, and then a sentence is replaced, never added. Other judges, robustness checks, ablations, how a gap splits and what was compared post hoc stay in the floats and on the result pages.
   - Copy each card from the project's contribution page. What may be changed there without asking (a new reading under an existing statement, a qualifier a reading forces) and what stays the user's: `../research-paper-writing/references/contribution-list.md`. Where the project has no contribution page yet, draft the cards from the idea pages and say in the caption that the wording is the user's to settle, unless the project's rules leave it to you.
0. Overview figure, the paper's Figure 1: the main contribution as a method that wins, drawn so a reader gets it before any table. The floats below are its evidence. Before drawing or redrawing it, read `references/overview-figure.md`.

Then the verdict and gaps tables (contributions page only), the main results, related work, and the rest, each specified in `references/build-page.md`, *Floats*.

One HTML file carries the contributions and the working-language draft, and nothing in it is kept twice (user ruling 2026-12-09). When the user asks for the working-language draft, add the abstract to this same file, after the floats (user ruling 2026-12-07), and republish it to the same URL. The draft carries no other prose: no introduction, related work, method, experiments or conclusion, no references and no appendix; the details live only in the paper's own draft (user ruling 2026-12-12). Once the page is the draft, it drops float 1, the verdict and gaps tables: whether the results are enough for a paper is said in the header's chip and in the reply to the user (user ruling 2026-12-12, chose A). Number the floats in page order. Where the project's paper rules build this page from a float source the paper's own draft also reads, edit that source and rebuild.

Writing rules, checked line by line before publishing:

- Every heading states the finding with our method as its subject.
- A heading that says "every", "all" or "each" is checked against the empty cells; restate it as "every cell that ran" when cells are empty.
- Print only numbers that appear on a result page. Differences, ratios and percentages derived from them may set a bar's length but are not printed.
- Each caption is the bold sentence plus one or two short sentences: the scope limit and the marks. A float has at most one note besides it. Title, note and caption together are at most 200 characters, the table and the drawing not counted, and a table cell at most 120 (user ruling 2026-12-24, on a table that carried seven notes, each inside the per-paragraph limit). This limit outranks every rule here or in `references/` that sends something to the caption. What does not fit goes into the row's small type or the column header when the table cannot be read without it, and otherwise stays on the result page: numbers the float already shows, metric definitions, how each baseline was adapted, run details, works left out of the table. A protocol detail that no result page holds goes into the HTML comment beside the float.
- Cutting a caption or a cell keeps what goes against our method: a comparison we lose or tie, and a direction that was not significant, stay in a few words.
- Tables follow `paper-table-craft` (call it as a skill, or read `../paper-table-craft/SKILL.md`) on p values, intervals and significance marks: no p value in a cell, a header or a caption; the p values stay on the result pages. A card's sentence may give the p of a difference that is not significant.
- A cell that says "running" is checked against the result page and the ledger before each republish; a reading that has landed replaces it, including one that goes against the earlier ones.
- Every float carries a conclusion a reviewer would not take for granted. A float whose conclusion is trivial (seeing the rendered output beats the same follow-up without it) is dropped; the design-choice table keeps its one-line verdict.
- Name the method and its variants in plain words that say what they do; the project's internal shorthand ("two-stage loop", "three-way composite") is replaced on the page, and so is a name a reader cannot expand into what it does ("call tolerance", "pad the shim", "won back"), and so is a one-word verb for the outcome of the project's own gate ("accepted", "taken in": say what was tested against what and that the new version replaced the old), and a variant's name is defined where it first appears by what each call carries. An arm that differs in context says which earlier messages it keeps and whether images from earlier rounds stay in them ("full history": every earlier answer, error and follow-up with that version's frames). A rename the user asks for also goes into the contribution and idea pages, not into dated ledgers.
- Test names are copied from the design page of that run, not inferred from the kind of measure.
- Each claim keeps its scope limits from the contribution page: not detected is not equal; one base, one split, part of a split.
- Main results (the overview figure's result panels and the main tables) are on the test split (user ruling 2026-12-08). Readings on the split the design was chosen on go into one ablation table whose title says it is that split. The main table's caption names what was seen before the design was fixed: a benchmark with no split, and any test reading read before the choice.

## 5. Ship

- Write the file in the project's HTML folder at its final path and run `python3 "$(readlink -f "<this skill's dir>")/scripts/check_page.py" <page>`. It loads the page in a headless browser from 320 to 1920px and in the dark theme, and reports script errors, anything past the viewport, a header or row label that wraps from 1300px up, SVG text the dark theme paints black, a prose column narrower than 1500px at 1920px, a p value in a table or a caption, a cost or time column in a table, and a heading, cell, card or float over §4's length. Fix what it reports; its last line is the verdict. For an edit add `--base <the commit before it>` (`HEAD` while it is uncommitted): only what the edit added is reported, the older problems are counted in one line, and that count goes in the reply.
- For a wrap, an overflow or a narrow column it reports, and for how wide the page is, how a table stacks on a phone and what the contents rail holds, read `references/build-page.md`, *Layout*.
- The project's own gate (pre-commit and CI) must hold the length limits too, since later edits do not all go through this skill. If it does not count headings, cells, whole cards and whole floats, add that check in the same commit as the page.
- Commit the page with a pathspec. If the project has `docs/html/publish.json`, publish with the publish-html skill: it sends each changed page to its registered URL, and a new page is first given an entry there with a null URL. Otherwise publish from that file, add the URL to the project's registry, and commit again. Republish to the same URL on later edits.
- Reply in chat. After a judgment, or an update that moved the verdict: the verdict sentence (and whether it moved since the last version), the weaknesses each with the item that closes it (§2), the link, the gaps with their ledger state, and last what changed on the page, in a line or two, and what it leaves out. After a named edit: what changed and the link.
