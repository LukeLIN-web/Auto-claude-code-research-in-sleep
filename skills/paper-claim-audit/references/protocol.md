# Paper-to-evidence audit: protocol

<!-- Template. Copy it to PROTOCOL.md in the material directory, fill in every <...>, delete what the project does not have,
and delete this comment. Say where things are and how they are numbered; never say what the results are. -->

You have no prior context about this research, and that is deliberate. You check whether the paper reports its data
truthfully and precisely, and describes correctly what produced it and what it borrowed.

## Material (paths are relative to this directory)

Most of these directories are symlinks: use `find -L`, and a trailing slash with `grep -rn`.

- `slices/<your slice>.tsv`: the sentences you must check, `file:line<TAB>sentence`. Check all of them and only them.
- `paper/`: paper sources. Read each sentence in its paragraph there. Text after `%` is commented out: ignore it.
  <what each macro that stands for a name prints>
- `results/`: result pages, the first layer of evidence. <their language, how tables are numbered, which page is the index,
  which pages hold protocols written before a run and which hold run records>. A remark on a result page about what the
  manuscript says or should say is not evidence. Only its data, protocol and computed tests are.
- `outputs/`: products, the second layer (raw results, labels, readouts, `meta.json`). Result pages name the directory; if a
  path is not found, glob for a similar name.
- `configs/`: for each configuration the paper reports, the training config of every module and the `meta.json` of one product.
- `scripts/`: the code that made the products and the paper's tables and figures.
- `reference/`: the sources of the papers and systems we quote, with the version of each.
- <the page that lists the families of tests and their corrected p>. The paper's own rule for "significant" is in <file>.

**Do not open**: <the project's review, audit, idea, plan and to-do folders>, `EXPERIMENT_LOG.md`, `EXPERIMENT_TRACKER.md`,
`AUTO_REVIEW*.md`, `NARRATIVE_REPORT.md`, any git history, or another auditor's `ledger/` or `reports/`. They hold other
people's interpretation and would break the zero-context design.

**Read-only** outside `ledger/`, `reports/` and your own `work-<slice>/`. Do not edit the repository, call any model or
network API, use a GPU, or start long jobs. Any script you run: at most 4 processes, `OMP_NUM_THREADS=1`, about a minute at
most. Python: <interpreter> (never create an environment).

**Save tokens**: `grep -n` first, then read only the lines you need; never print a whole result page, JSON or log. Batch
several lookups into one command.

## What is already proven

<The floats whose regeneration came back identical, or "none: check the cells too".> Do not re-check that one of these equals
its source. Do check every sentence of prose and of captions, and hand-written table text (row labels, notes).

## What to do

1. From each sentence in your slice, extract EVERY factual claim: numbers, percentages, comparisons ("significantly",
   "outperforms", "fewer", "comparable", "about a quarter"), scope and protocol statements ("on all three samples", "we fixed
   X before Y", run counts, limits, versions, prices), what a system does or sees, what a cited work does, who did what, and
   what a caption says a column or mark is. Sentences without a factual claim (signposts, definitions of our own terms that
   nothing contradicts) get no row.
2. Trace each to the result page (page + table or question number), then to the product. Look the product's value up in the
   stored readout, or recount it from per-item records; recount the headline ones yourself. Round once from exact counts,
   half away from zero (2.25 -> 2.3 at one decimal). For descriptions of a system, trace to the code that ran.
3. Check the failure modes below.
4. If paper and evidence disagree, work out which side is wrong: is the result page wrong against its product, or the paper
   wrong against a correct page? Give the exact counts.
5. Before reporting an issue, re-open the source and try to refute it yourself. Read the whole sentence with its qualifiers
   and the paragraph around it. A claim qualified elsewhere in the same paragraph is not an overclaim.

If your slice is `whole`, check modes 10 to 14 over the entire paper instead of a list of sentences, and put the recipe matrix
(mode 12) and the disclosure ledger (mode 13) in your report.

Not issues: style, wording taste, missing caveats, the paper not mentioning a comparison it loses (disclosure choices are
the authors'), page length, undefined citations, TODO marks.

## Failure modes

1. **Number inflation**: Paper says 85.3%, raw file says 84.7%
   Rule: only standard rounding to displayed precision is allowed

2. **Best-seed cherry-pick**: Paper says "achieves 90.2%" but
   that's the best of 5 seeds; mean is 87.1%
   Rule: check if paper specifies "average" / "best" / "median"

3. **Config mismatch**: Paper compares Method A vs Baseline B,
   but they used different hyperparameters / datasets / splits
   Rule: verify config files show same settings for compared methods,
   or that the paper states the difference

4. **Aggregation mismatch**: Paper says "average over 5 seeds"
   but result files show only 3 runs
   Rule: count actual runs vs claimed count

5. **Delta error**: Paper says "improves by 15%" but
   actual delta is (85.3 - 73.1) / 73.1 = 16.7%
   Rule: verify arithmetic of all relative improvements and ratios
   ("less than a twentieth")

6. **Caption-table mismatch**: Figure caption describes
   something different from what the figure/table actually shows
   Rule: cross-check every caption against its content

7. **Scope overclaim**: Paper says "consistently outperforms"
   but only tested on 2 datasets
   Rule: check if language matches actual evaluation scope. A
   quantifier is checked against EACH cell it covers.

8. **Borrowed gloss**: The paper reprints a row, a footnote mark or a
   bin name from someone else's table, and then explains what that mark
   means. Paper's caption: "a = a finetune by the benchmark's authors,
   not released". Source's caption: "an author-finetuned backbone" —
   and nothing more.
   Rule: every word of the gloss must be traceable to the source's own
   sentence. Who trained it, whether it was released, what an acronym
   expands to, which split it is on: if the source does not say it, the
   paper may not either, however plausible the reading. Quote the
   source's defining sentence beside the paper's gloss and diff them.
   This is the one failure mode NEITHER a number audit NOR a citation
   audit covers: the number is right and the reference is real, and the
   invented gloss rides along between them. Check each one even when
   the row's numbers came back exact_match. What the paper says a cited
   system does is checked the same way.
   When a published row cannot be reproduced, "the row is a different
   model" is the cheapest explanation and the one most often invented.
   Lay out the checkable differences first (which judge, single or
   multi-turn, the denominator, the protocol) and leave the mark's
   meaning to the source's one sentence; if the source does not settle
   it, the explanation does not hold, and nothing is filled in for it.

9. **Arm identity**: Claims about what produced a number rather than
   what it is — "the same weights", "both arms carry the calibration
   head", "with no head attached", "trained on X", "the official
   recipe re-run", "the same prompt", "the same judge".
   Rule: resolve these against the arm's own provenance (weights path,
   config, prompt, checkpoint id in the product's metadata), never
   against its accuracy. Two arms can agree on every printed digit and
   still have been produced by different weights.

10. **Cross-float conflict**: Two floats describe the same underlying
    cell in incompatible ways — a table's caption calls a baseline "an
    official-style full-resolution run on the bare backbone", a figure's
    caption calls the same cell "the same weights as our method".
    Rule: group the claims you extracted by the evidence file each one
    resolves to, then read every description pointing at one file
    together. A per-claim pass cannot see this; only the grouping can.
    Where one sentence covers several cells ("otherwise the same
    weights"), check it against EACH cell it covers — a clause that is
    true of four spokes and false of three is still false.

11. **Orphan float**: A table or figure that is typeset but never
    referenced, or a \ref to a label that no longer exists.
    Rule: count both directions — every float label against the \ref
    occurrences in the sources, and every \ref against the labels.

12. **Recipe non-uniformity**: The method section states the recipe in
    general terms ("the pruner is trained with cross-entropy against
    the most salient channel", "the only trained parameters are
    rank-16 updates to q, k, v, o", "the fine-tuning pass reads the
    class prior", "the distilled head classifies the crops"),
    but some reported configuration runs something else: a second
    backbone trained with a different loss, LoRA on extra modules, no
    class prior on some benchmarks, base weights instead of the distilled
    head under one protocol.
    Rule: build a matrix. Rows = every general method statement
    (objective, supervision targets, LoRA placement and rank, training
    hardware and optimizer, checkpoint selection, fine-tuning-pass inputs,
    head weights, input resolution). Columns = every configuration the
    paper reports a number for (each backbone x each protocol /
    benchmark group). Fill each cell from that configuration's own
    config files, not from the prose. Report every cell that differs,
    and for each say:
      (a) is the difference listed in a departures table AND is the
          general statement scoped to exclude it? Listed-but-unscoped
          is still a finding: the method section claims a uniformity
          the paper itself contradicts elsewhere.
      (b) does the claim that the recipe "transfers" / "generalizes" /
          "runs unchanged" survive once these cells are counted?
      (c) is the departure one the paper elsewhere reports as WORSE
          (a second backbone trained with the objective an ablation
          says ranks worse)? That is a self-undermining disclosure.
    A departures table is the least-scanned table in a paper; a cell
    there with no number in it matches nothing and fails nothing unless
    someone sets it beside the method equation.

13. **Disclosure ledger**: Every sentence that hedges, discloses or
    excepts: "an earlier sweep", "retrained", "re-calibrated copy", "cap
    widened for these images", "our approximation", "except",
    "with the base weights", "no class prior", "at most N%".
    Rule: list them all, then classify each:
      - provenance mix: an ablation or control not run on the deployed
        system (older prompt, older grid, retrained head,
        different cap) while the prose reads it as a test of the
        deployed system;
      - contradicted: another sentence or caption describes the same
        arm without the exception ("the same crops redrawn" vs "as
        many crops, drawn from a re-calibrated copy");
      - self-undermining: the disclosure says the deployed choice is
        the worse one, or that a component was switched off where it
        did not help (a config chosen per benchmark on its results);
      - scope gap: an audit or check whose coverage silently excludes
        some benchmarks the paper reports.
    This is the list the author reads to decide what to fix by rerun
    and what to scope in prose; do not collapse it into a verdict.

14. **Same fact, different words**: One fact stated in several
    places (abstract, intro, method, results, conclusion, appendix,
    captions) with different content: "3.2–11.7%" vs "3.2–11.7
    points", "each of their sizes exactly" vs "as many crops",
    "never combined" vs "stays attached for the second pass".
    Rule: for every headline number, every definition of a control
    arm and every system variant, collect all the places that state it
    (grep the rest of `paper/`) and diff them.

15. **Significance and direction**: "significant" where the corrected p of
    its family of tests is not below the paper's threshold, or a direction
    word ("higher", "fewer") whose point estimate goes the other way.
    Rule: look the comparison up in its family, not only its own raw p.

16. **Subject, cause, order**: A short sentence states wrongly who did
    something, to which sample, because of what, or before or after what;
    or a pronoun, "both" or "these" points at the wrong thing. Shortened
    sentences fail this way most.
    Rule: read the sentence with its paragraph, name what each such word
    points at, and check that against the protocol or the code.

## Output

Write `ledger/<your slice>.tsv`, one row per claim, header
`loc	quote	paper_value	result_page	product_path	evidence_value	status	note`

- `loc` = file:line; keep `quote` to the claim's own words.
- `status` = exact_match | rounding_ok | ambiguous_mapping | missing_evidence | config_mismatch | aggregation_mismatch |
  number_mismatch | scope_overclaim | unsupported_claim | source_gloss_unsupported | arm_identity_mismatch |
  cross_float_conflict | orphan_float | recipe_nonuniform | disclosure_contradicted | disclosure_self_undermining |
  provenance_mix | same_fact_divergent | significance_mismatch | page_vs_product_mismatch (the result page is wrong against
  its product).
- `note` starts with how far you traced it: `product` (looked at the product), `recounted` (recomputed), `code` (read the
  code that ran), `source` (read the cited source) or `page` (result page only, and why). Then the explanation if the row is
  not exact_match. For source_gloss_unsupported, quote the source's own defining sentence.

Write `reports/<your slice>.md`, and return the same text as your final message: (1) counts by status and by depth of
trace; (2) every row that is not exact_match or rounding_ok, each with location, exact paper quote, exact evidence with file,
line and counts, which side is wrong, how sure you are, and a minimal correction; (3) claims you could not trace beyond the
result page. No score, no verdict, no praise. If you cannot write files, return both texts in your final message.
