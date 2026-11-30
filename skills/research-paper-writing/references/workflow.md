# Drafting workflow

Read this before drafting a section from scratch or rewriting a whole section. Editing sentences of a finished
section does not need it. The scope of `SKILL.md` applies throughout: what the steps say about the title, Abstract,
contribution list, Related Work or Conclusion does not apply.

## What persuades

Rewrite toward a reviewer-friendly, high-clarity draft. Prioritize first-impression quality (figures, tables,
layout), logical flow and evidence-backed claims.

Award papers persuade through:

1. **A sharp motivation** — credit to specific prior work, then a concrete gap (what fails or is missing, when, and why), set up as a tension the paper resolves.
2. **An idea about the problem** — an observation from which the method follows, stated directly; a short handle for the idea when there is one (“next-brick prediction”).
3. **Clear positioning** — the closest work is named and one checkable difference is stated.
4. **Confident, evidenced claims told as a story** — results as claims with one or two headline numbers; the work is promoted where the evidence allows; a stance when the results support one. Weaknesses belong in the Limitations section, not in the Abstract or Introduction (author preference).
5. **Plain, rhythmic prose**. Each claim is stated once. Short, quotable sentences at the pivots (the bottleneck, the cause, the idea); the rest are full sentences (mean 20–24 words) that carry their reasons through *because*, *while*, *by*, *which*, not through trailing “, making …” clauses. Few logical connectors; colons allowed, **no dashes** (author preference). Mechanisms and examples instead of adjectives, short background, no implementation details.

## Writing order
The order in Peng Sida's notes, for context on what exists when each part is written:

1. Sketch a clear pipeline figure.
2. Settle the paper story, write the Introduction plan, and list the comparison experiments and ablation studies.
3. Plan and write Method while running experiments.
4. Revise Introduction and Method while running experiments.
5. Once experiments are mostly done, plan and write Experiments.
6. Polish the pipeline figure and draw the teaser.
7. Plan and write Related Work.
8. Review the paper; revise Introduction, Method and Experiments.
9. Plan and write the Abstract.
10. Choose the title.
11. Review and revise repeatedly.

## Steps

Do not write prose before Step 4. Under the scope of this fork the steps serve the Introduction's structure,
Experiments and figures; what they say about the title, Abstract and contribution list does not apply.

### Step 0 — Intake (two input modes)
**Mode A: intake form.** If the user provides an intake JSON (exported from `assets/intake_form.html`, schema `bestpaper-intake/v1`), run `python3 scripts/intake_to_brief.py <file.json> --out brief.md --bib refs.bib` (paths relative to this skill folder) and work from `brief.md`; exit code 2 means a required field is missing. If the user describes the work in free text, load `references/intake-form.md` and map the description onto it. When a user has no material ready, point them to `assets/intake_form.html` (a local, offline form that exports JSON; the form is in Chinese).

**Mode B: complete abstract in.** If the user pastes an existing abstract (optionally with the introduction), do not rewrite it blindly. First reverse-engineer it into the intake fields of `references/intake-form.md` (task, dominant prior approach, gap and its reason, closest work, key insight, method components, results with numbers) and show the user a short table: field, what the draft says, status (present / vague / missing). Facts, numbers and terminology in the draft are the user's and are kept verbatim; never add a result, baseline or reference the draft does not contain. Then handle missing fields as below, and continue with Steps 1–8. In `report.md` add a **change table** (original sentence → revised sentence → reason, citing the award-paper pattern it follows) so the author can accept or reject each change.

In both modes:
- If a **required** field is missing (key idea, concrete gap with its reason, closest work, results with numbers), ask once in a compact list **before drafting**. In the same message, ask for the memorability fields that are empty (efficiency, integration with existing pipelines, supported inputs, applications, a concrete example, what is surprising, the trend it follows, the team’s name for the idea): these, not the prose, are what made award abstracts stand out in our comparisons. If the user cannot answer now, continue with `[TODO: …]` placeholders. Ask in plain text; do not depend on any agent-specific question tool.
- Never invent results, numbers, baselines, datasets or references.

### Step 1 — Claim, tension, handle, stance, headline numbers
Clarify the paper story before any sentence-level edit: answer the four backward questions of `references/introduction.md` ("Backward First, Then Forward").
Write these for yourself (they go into `report.md`, not the paper):
- **Claim**: `We show that [method/finding] [achieves what] [under which setting], because [key reason].`
- **Tension type**: tradeoff / capability-missing / obvious-fix-too-costly / unexplained-phenomenon / open-question / belief-overturned (`routing.md`).
- **Insight**: the observation about the problem the method follows from, written as a plain statement.
- **Handle** (optional): a short phrase naming the idea, distinct from the method’s name. Use the user’s term if they have one; otherwise propose one in the report. When there is a handle, put it in the title.
- **Closest work**: 1–2 works and the checkable difference (mechanism, scope, cost, assumption, input, output, evaluation).
- **Stance** (optional): what the work changes for the field, only if the results support more than “better on benchmark B”.
- **Headline numbers**: the 1–2 results that carry the claim.

### Step 2 — Route
Load `references/routing.md`. Choose the paper type and motivation type; note the abstract arc and introduction plan.

### Step 3 — Claim map
Load `references/claim-calibration.md`. List each claim with its evidence and the **strongest wording the evidence supports**. Use it to make claims confident where supported and scoped where not — never to add disclaimers. Mark headline / supporting / table-only numbers.

### Step 4 — Skeleton
Build the plan coarse to fine: a paragraph-level plan, then a sentence-level plan under each paragraph (`references/introduction.md`, "From story to sentence plan"). For each Method or Experiments subsection the plan names motivation, design and technical advantage where they apply.
Load `references/introduction.md` and `references/abstract.md`. One line per paragraph (its message = its first sentence); one line per abstract sentence. Check against the award-paper tiers (`introduction.md`, "What Award Introductions Contain"):
- **always**: credit to specific prior work → gap with reason → method → results;
- **usual**: opening setting or concrete scene; the insight just before the method;
- **for method papers**: a contrast with the closest work after the method;
- **always last**: the contribution list, written by the authors (`introduction.md`, "Contribution List"); a stance before it is optional.
The abstract defaults to Setting → Gap → Method → Result (`abstract.md`, "Versions").
Mark the **pivot sentences** (the bottleneck, the cause, the tension, the idea); they will be short and quotable. Then make a **claim index**: list every claim (gap, insight, each advantage, each result, stance) and the one paragraph where it appears. A claim listed under two paragraphs is merged into one. Generic field background gets at most two sentences.

### Step 5 — Draft with exemplars
Rewrite paragraph by paragraph, one message per paragraph, stated in its first sentence. Load only the section guide of the section being written, not all of them.
For each paragraph, read 2–3 award-paper paragraphs with the same function and, if possible, the same paper type: `python3 scripts/find_exemplars.py --para <function> --type <L*>`; for sentences, `python3 scripts/find_exemplars.py <move>` or `--phrases <function>`; for whole introductions, the route’s card in `references/exemplars/cards/`. Learn their order of information and rhythm; never copy a sentence or a run of ≥ 6 words. Write in the authors’ voice (“we”, “our model”); never describe the user’s input as “supplied”, “provided” or “reported”.

### Step 5b — Method and Experiments (when requested)
1. Extend the claim map into an **evidence map**: claim → method subsection → experiment (table/figure) → ablation, each evidence entry marked main text or appendix. Claims without evidence are softened in the introduction or get an experiment `[TODO]`; a claim whose evidence is all in the appendix gets its decisive table, figure or number moved into the main text (`SKILL.md`, Rules: "Keep the main text self-contained").
2. Method: follow `references/method.md` (opener, preliminaries, one subsection per component with need → mechanism → property, objective, optional discussion). Mechanisms, equations and losses the user has not given are `[TODO]`; never invent them.
3. Experiments: follow `references/experiments.md` (opener, setup, claim-first results per benchmark, ablations that mirror the claims, analysis, limitations). Tables use booktabs with `\TODO{}` cells for missing numbers.
4. Limitations are usually not written. When a paper needs them, they go in the experiments or a separate section, never in the abstract or introduction.

### Step 5c — Figure plan and figures (whenever Method/Experiments are written, or when asked)
Load `references/figures.md`.
1. Make the **figure plan** from the evidence map: one row per figure with its place, the claim it carries, its type, panels, the material needed, its status and the caption's takeaway sentence (`figures.md`, "The Figure Plan"). Every main claim has a figure or a table in the main text; every figure carries one claim. Pick the medium by "a figure before a table, a table before prose" (`SKILL.md`, Rules): a planned table whose conclusion is a shape becomes a figure row.
2. Choose **Figure 1** by route (`figures.md`, "Choose by route"): `diagnosis`/`contrast-results` for `failure`, `contrast-schematic` for `cost` and `insight`, `showcase` for `capability-gap`/`trend`, `plot` for scaling and re-examination, `concept` for mechanism and theory, `resource` for datasets. In two-column templates the teaser goes on page 1, usually full width; the method overview lands on page 2 (`../shared-references/manuscript-craft.md`, user 2026-10-31 and 2026-11-30).
3. **Draw now** what the user has stated: schematics of the mechanism (Figure 1 contrast panels, method overview, query or data-flow illustrations) in TikZ with `assets/figures/figures_preamble.tex`; parts whose mechanism is `[TODO]` are drawn dashed. **Leave as placeholders** everything that shows results (renders, qualitative grids, plots, numbers): a blank framed area of the planned size whose caption carries the full plan as `\FigPlan{…}`. Plots the user has data for use `assets/figures/plot_style.py`.
4. Captions open with the takeaway (`figures.md`, "Captions"); method colours, names and symbols are the same in every figure and match the text.

### Step 6 — Output
- **LaTeX template given** (e.g., a CVPR author kit): load `references/latex-output.md` and follow it.
- **No template**: write Markdown (`# Abstract`, `# Introduction`).
- The paper text contains no move labels, workflow comments, or bracketed notes other than `[TODO: …]` / `\todo{…}`.

### Step 7 — Check
1. Run the two checkers as `SKILL.md` § Checkers gives them: `check_draft.py` on the introduction and the experiments section, `check_figures.py` when the paper has figures.
2. Fix every `ERROR`; fix or justify each `WARN`.
3. Semantic checks:
   - Specific prior work is credited before the gap; the gap is concrete (what fails, when, why) and the tension is resolved by the idea.
   - The insight is an observation about the problem, stated directly, not a hypothesis and not a description of the architecture.
   - The closest work is named with one checkable difference (method papers).
   - Results are claims at the strongest supported level, with headline numbers; the work is promoted where evidence allows; nothing is claimed that the evidence does not support (no unscoped “first”, “state-of-the-art on all benchmarks”).
   - No limitation, failure case or disclaimer in the Abstract or Introduction; mixed results are scoped to the wins.
   - No defensive qualifiers about the protocol; no implementation details.
   - Abstract, introduction and contributions state the same claims with the same strength.
   - Nothing is said twice inside the introduction (insight, research questions, results, advantages).
   - Read the draft aloud once: if several consecutive sentences each carry one bare fact, merge them so that each sentence carries a relation (cause, contrast, means, consequence).

4. Reverse-outline each section after writing it (`does-my-writing-flow-source.md`, "The check").
5. Review the finished draft as a skeptical reviewer with `references/paper-review.md`: append and answer the five-dimension self-review question list, and revise until every high-risk question is resolved.

### Step 8 — Deliver
1. The paper files (LaTeX project or Markdown).
2. `report.md` for the authors: claim, tension type, insight, handle, closest work, route, claim map, `check_draft` summary, `[TODO]` list, questions, **notes for the Limitations section** (weaknesses deliberately left out of the abstract/introduction), and, when figures were planned, the **figure plan** table with the material each placeholder needs and the `check_figures` summary.
3. When asked to rewrite or draft a section, the reply itself carries:
   - A compact section outline (3-7 bullets). For the Introduction, the outline is the answers to the four backward questions, the four-step forward story and the paragraph-level plan (`references/introduction.md`). Take the contributions for backward question (2) from the authors' contribution list; never draft them.
   - Revised paragraphs with explicit paragraph roles (opening/challenge/method/advantage/evidence).
   - A short self-review checklist covering clarity, flow, terminology consistency, unsupported claims, and missing evidence.
   - A claim-evidence map for each major claim in the revised text using `Claim: ... | Main-text evidence: ... | Appendix evidence: ... | Status: supported / appendix only / needs evidence`. A claim marked `appendix only` gets its decisive evidence moved into the main text (`SKILL.md`, Rules: "Keep the main text self-contained").

## Rules that apply while drafting

The rules of `SKILL.md` hold here too. These apply only when new text or figures are being written:

- Never fabricate numbers, datasets, baselines, citations or results.
- Never cite a key that is not in the user’s bibliography; mark missing references with `[TODO: cite …]`.
- The Abstract and Introduction tell the story; tables tell the numbers.
- No generic openings (“has attracted increasing attention”, bare “plays an important role”).
- **Figure and table numbers from notes or intake forms** refer to the author’s full draft. Do not cite them in the abstract or introduction unless the figure is part of the paper being written; list the example and its figure in `report.md`.
- **One aphorism.** Use at most one or two contrastive maxims (“X is not Y”) for the thesis; state the rest as plain fact.
- **Keep what makes the draft memorable.** When revising for a checker WARN, do not merge away the short pivot sentences, the cause sentence, or the handle in the title; fix the WARN elsewhere or justify it. A memorable draft that is slightly off the corpus statistics beats a statistically average one.
- **Never fabricate figure content.** No invented result images, renders, curves or numbers in figures; schematics show only mechanisms the user has stated. Results figures stay placeholders with their plan in the caption until the authors supply the material.

## Files by step

- Abstract (only as the Markdown draft the authors asked for, `SKILL.md` Scope): `references/abstract.md`
- Paper review: `references/paper-review.md`
- Example bank index: `references/examples/index.md`

| File | Load at |
|---|---|
| `references/intake-form.md`, `assets/intake_form.html`, `scripts/intake_to_brief.py` | Step 0 |
| `references/routing.md` | Step 2 |
| `references/claim-calibration.md` | Steps 3, 7 |
| `references/corpus-profile.md` | when you need the award-paper statistics |
| `references/exemplars/` (`paragraphs.jsonl`, `phrasebank.csv`, `moves.jsonl`, `cards/`), `scripts/find_exemplars.py` | Step 5 |
| `references/style-rules.md` | Steps 5, 7 |
| `assets/figures/` (`figures_preamble.tex`, `teaser_strip.tex`, `overview_tikz.tex`, `qualitative_grid.tex`, `bestpaper.mplstyle`, `plot_style.py`) | Step 5c |
| `references/latex-output.md` | Step 6 (LaTeX) |
| `scripts/check_draft.py`, `scripts/style_metrics.py`, `references/corpus/corpus_stats.json`, `scripts/check_figures.py` | Step 7 |
