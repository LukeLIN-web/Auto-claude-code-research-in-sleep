---
name: neighbor-float-gaps
description: "Compare a paper draft's figures and tables with those of its closest papers and list what the draft is missing. Reads every float of about twenty neighbors from their LaTeX source, groups the floats by the job each does for its paper's argument, inventories the draft the same way, and ranks the gaps by the claim each would carry, whether its data exists, what it would replace on the page and whether it would expose a number unfavourable to our method. The user picks; the chosen floats are then drawn in the neighbors' exact form. Use when the user says 看看相关论文怎么画图画表、我们缺了啥图表、对照近邻的图表、别人的图表怎么做的、图表还缺什么、该补什么图, \"what figures are we missing\", \"how do related papers plot this\", \"compare our figures and tables with prior work\". Not for how one figure looks in print (paper-figure-craft), what a table may hold (paper-table-craft), fitting floats onto pages (paper-float-compact), or planning the figures of a paper not yet drafted (research-paper-writing, references/figures.md)."
argument-hint: "[the draft's main.tex] [optional: the neighbor list, or the project's notes directory]"
allowed-tools: Bash(*), Read, Write, Edit, Grep, Glob
---

# Neighbor float gaps

A draft's tables can be as complete as its neighbors' and still miss the figure that states its claim at a
glance. What the closest papers draw is what a reviewer from that subfield expects to see: a gating method read
by someone from the cascade/routing literature is looked for on a cost–quality plane, and a self-built benchmark
is looked for in a composition table. This skill finds those expectations, sets them against the draft, and
hands the chosen gaps to the craft skills.

## What this skill owns, and where the rest lives

| Need | Owner |
|---|---|
| Fetching a paper's LaTeX source, version check, truncated output | `close-reading`, step 3 |
| How a figure looks in print, its caption, its colours, cost drawn as bars | `paper-figure-craft` |
| What a table may hold, its caption, how many numbers the prose may print | `paper-table-craft` |
| Page budget, merging two floats, where a float lands | `paper-float-compact` |
| Figure plan for a paper not yet drafted, award-paper float statistics | `research-paper-writing/references/figures.md` |
| Where the project keeps literature notes, and their format | the notes directory's own rules file |

## Steps

1. **Pick the neighbors**, about twenty, in three groups, and write down which group each came from:
   - *same decision*: papers that solve the decision the method makes, even in another field (a method that
     decides when to call an expensive model has the cascade and routing papers as neighbors);
   - *same setting*: papers on the same kind of system, agent or benchmark;
   - *cited prior systems*: the closest systems the draft's related work already compares with.
   Start from the project's notes list; concurrent work counts. Say in the reply which neighbors were read.

2. **Fetch every source whole**, appendix included: `arxiv-to-prompt <id>vN` into a scratch directory, with the
   checks of `close-reading` step 3. A benchmark or system with no paper: read its repository's README and data
   notes, and record which files and on what date. Never an HTML rendering or a fetch summary: they drop captions,
   table cells and the appendix, which is where half of the floats live.

3. **List every float** with the script:

   ```bash
   python3 scripts/floats.py <scratch>/*.tex            # one block per paper: MAIN/APP, environment, drawn, label, caption
   python3 scripts/floats.py --tsv <scratch>/*.tex      # one row per float, for counting
   ```

   A caption that does not say what is plotted (the axes, their scale, the baseline line, the marks) sends you
   to the drawing: the pgfplots code in the source, or the figure file under `~/.cache/arxiv-to-prompt/<id>vN/`
   (`pdftotext -layout`, or render it). Reading twenty papers' floats is mechanical and can be split across
   parallel readers; each returns the float list, not a judgment.

4. **Group the floats by the job they do for the argument, not by chart type.** Two bar charts can do different
   jobs and a scatter and a table can do the same one. Jobs that recur across fields:
   - puts cost and quality on one plane with a baseline the method must beat (the random mixture of the cheap
     end and the expensive end, or the convex hull of the baselines);
   - reports the two branches of a gate separately (what was escalated and what was settled without escalation);
   - breaks the error down by category (per class, per failure type, a transition matrix);
   - measures the motivating observation before the method appears;
   - describes the composition of a self-built dataset or benchmark;
   - contrasts features with prior systems (✓ / ◐ / ✗);
   - walks one episode as a case;
   - states the procedure as an algorithm box;
   - draws uncertainty (intervals on points or bars).
   Look for comparisons the final score misses, such as where a gain first appears or how much each system
   spends on the same tasks.
   For each job record how many neighbors use it, which ones, whether in the main body or the appendix, and the
   exact form: axis scales, which baseline line, which marks, what is in the rows and columns.

5. **Inventory the draft the same way.** `python3 scripts/floats.py <draft>/main.tex` follows `\input` and
   `\include`, and lists a figure set with `\captionof` outside a float environment. Render the compiled PDF and
   look at each float. Map every draft float to a job, then list each claim of the introduction, contributions
   and experiments whose only support is a sentence.

6. **Write the gap list**, one entry per job the neighbors do that the draft lacks or does in a weaker form,
   ranked by importance (how many neighbors use it; whether it would carry a headline claim). Each entry states:
   - the claim of ours it would carry, quoting the sentence that now carries it alone. A form being common among
     neighbors is not a reason by itself;
   - the data: already in the result files (name them), needs a new reading of existing artifacts (no new runs),
     or needs a new experiment;
   - the page budget: what it replaces or merges with. When the main body is at its limit and the project fits its
     pages now, a new float in the body must replace or merge another. A project whose rules leave the page count
     to the last day takes the float where it belongs and leaves the cut for then;
   - the exposure: every number the float would draw that the paper does not print yet, and which way each one
     points (next section). Mark an unfavourable one ⚠ and leave the choice to the user.
   Close with one line on what already matches the neighbors, and one on the neighbor habits the project's own
   rules forbid (intervals printed in tables, a Δ beside two drawn levels): those are not gaps.

7. **Record the conventions, not the gaps.** Write the jobs, with the neighbors that use each and their exact
   form, into the project's literature-notes directory as one page under that directory's rules, and point to it
   from its index. The gap list goes only in the reply: it changes with every revision of the draft.

8. **Let the user choose.** Give the options as a short list, one marked recommended, each naming what it would
   expose. Draw nothing before the answer.

9. **Draw each chosen float in the neighbors' exact form** (next section). First read
   `paper-figure-craft` for evidence, drawing and caption, `paper-table-craft` for tables, `paper-float-compact`
   for the page. A float that needs a new reading of existing artifacts gets that reading written into a result
   file first, so the figure's numbers come from a source of truth (`paper-figure-craft`).

10. **Report what was left out**, with the direction of each: every number not drawn because it is unfavourable,
    every row or category omitted because no item has it, every correction made to the draft's description of a
    prior system, and every sample on which the measured observation is weaker than on the one drawn.

## Drawing each job

**Worked case.** Check that the records show the decision the figure would explain. See
[choosing a real example](../paper-figure-craft/references/qualitative-example.md).

**Rates and costs.** See [bar charts](../paper-figure-craft/references/bars.md) for splitting a rate by stage
and keeping a matched comparison distinct from a full-set estimate.

**Cost–quality plane.** Before proposing a merge, check
[which measurements belong together](../paper-figure-craft/references/cost-quality-plane.md#which-measurements-belong-together).
Use a log cost axis with zero-cost systems in a column behind a break. Encode role by hue and model by marker
shape. Shade the region our method dominates, draw the Pareto front over every system as a dashed line and
mark the random mixture at our cost with a hollow point.

**Feature matrix (✓ / ◐ / ✗).**
- Columns: properties our method has that some prior system lacks, each defined in one clause of the caption.
  Define ◐ as a partial form and apply each column by its letter: a cheap check of something other than what the
  column names is ✗, not ◐. Drop a column whose cells depend on a reading of the input (is a terminal screen a
  transcript?), and one that most prior rows fully have unless it separates one group of rows from another.
- Rows: the systems the related work names. Merge rows that are identical in every column into one row citing all
  of them; drop a row that another row matches or beats in every column; leave out systems of another kind.
- Evidence: every cell from a primary source, with the file and line or the section: the code at a named version,
  the documentation page with its date, the paper's source. Parallel readers can gather it; give them the column
  definitions first. Keep the marks and their evidence on one notes page and generate the table from it, with a
  check that our method is the only row with every property.
- The evidence can contradict the draft. When a prior system turns out to have part of a property the draft
  treats as ours, mark it ◐, correct the sentence that describes that system, and tell the user: a novelty claim
  may rest on it.
- Neighbors put it in related work. In a two-column venue, four mark columns beside cited names need the full
  text width.

**Composition of a self-built sample.** Rows for its size first (the units it comes from, all items, the labeled
items), then the share of each label among the labeled items. Cross-check every count that two result tables both
give. A label no item carries gets no row; the prose describing the sample says so.

**The motivating observation.** Draw only the population the observation's sentence names, read the same quantity
on the other samples, and report it if it is weaker. A category with no items gets no row and is reported. Colour
by the branch of the gate, in the hue the method diagram gives that stage, with grey for what goes on to the
expensive step. Point to it from the sentence that states the observation. With the user's approval it can take
the place of a weaker part of the teaser figure.

**First reference to an appendix float.** Appendix floats are numbered after the body's, so a body sentence that
points at an appendix table before the body's first table is referenced breaks the ascending order of first
references. Point at the appendix section from the body and reference the table from the appendix's own prose.

## Check every coordinate before proposing a float

- **List every coordinate a proposed float would draw**, and for each check that the paper already prints it and
  which way it points. A merge is where this goes wrong: merging a cost-only figure into a cost–quality plane
  forces a quality coordinate for every arm the cost figure had, and some of those may sit better than our method.
  Say so in the option, with the direction. If one is unfavourable, offer a form that keeps only the old figure's
  quantity, such as its cost bars as a panel of the merged figure.
- **Before claiming that our method is Pareto-optimal**, compute the front from the point estimates over every
  system the figure draws. Say whether a variant added later (another model, another budget, our method with a
  different component) would push our point off the front. Being on the front is a point-estimate statement;
  whether a comparison is significant stays the prose's job.
- **A figure that only repeats a table already in the paper** is not a gap filled; it is a merge or a
  replacement, and the entry says which float it retires.
