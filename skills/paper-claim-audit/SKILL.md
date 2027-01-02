---
name: paper-claim-audit
description: "Zero-context verification that every number, comparison and scope claim in the paper matches raw result files; that every claim about what produced a number (weights, recipe, arm) and every borrowed gloss traces to its source; that each general method statement holds for every configuration reported; and that no caveat contradicts the rest of the paper. Uses a fresh cross-model reviewer with no prior context. Use when user says \"审查论文数据\", \"check paper claims\", \"verify numbers\", \"论文数字核对\", \"检查表和图有没有事实错误\", \"论文还有哪些 caveat / 奇怪的披露 / 不一致\", or before submission."
argument-hint: "[paper-directory]"
allowed-tools: Bash(*), Read, Write, Edit, Grep, Glob, Skill, mcp__codex__codex, mcp__antigravity__antigravity, mcp__antigravity__antigravity-reply, mcp__grok__grok, mcp__grok__grok-reply, mcp__claude-review__review, mcp__claude-review__review_reply, mcp__claude-review__review_start, mcp__claude-review__review_reply_start, mcp__claude-review__review_status
---

# Paper Claim Audit: Zero-Context Evidence Verification

> **Before each reviewer slot**, follow [Selectable Reviewers](../shared-references/reviewer-backends.md):
> resolve invocation → `.aris/reviewer.json` → Claude Code default (Codex MCP)
> with `reviewer_route.py` through the canonical helper resolver, preserving this
> slot's tier, fresh contexts, source/image inputs and deterministic gates.
> Codex examples/pins below apply only to `backend=codex`; other routes use their
> own first-call/reply contract. Save the route and actual returned identity;
> unavailable selections are `REVIEW_UNAVAILABLE`. Classify acceptance from actual
> families/completion/scope. Forward invocation reviewer/model/effort overrides
> to reviewer-bearing children. Generation workers are unchanged.


> 🔒 **Do not wrap this skill in `/loop`, `/schedule`, or `CronCreate`.** It is
> verdict-bearing — it judges paper-to-evidence fidelity with a deliberately
> zero-context fresh reviewer. Re-firing that verdict on a wall-clock timer adds
> no new signal (it changes only when the *paper or results* change). Schedule
> the *external wait that precedes it* — paper draft ready → then audit
> **once**. See
> [`shared-references/external-cadence.md`](../shared-references/external-cadence.md).

Verify that every claim in the paper matches raw evidence for: **$ARGUMENTS**

## Why This Exists

The executor writes experiments AND writes the paper. It "knows" what the results should be. This creates confirmation bias:
- Rounding 84.7% up to 85.3%
- Reporting best seed instead of average
- Citing metrics from a different experiment config
- Claiming "improves by 15%" when the delta is actually 12.8%

A **fresh reviewer with zero prior context** catches these because it has no expectations — it just compares paper text vs raw files.

## How This Differs From Other Audit Skills

| Skill | Question it answers |
|-------|-------------------|
| `/experiment-audit` | Is the experiment code honest? (fake GT, normalization fraud) |
| `/result-to-claim` | Does the data scientifically support this claim? |
| `/citation-audit` | Is the reference real, and does that paper support being cited here? |
| **`/paper-claim-audit`** | **Does the paper report the data truthfully and precisely — and describe correctly what produced it and what it borrowed?** |

**Mind the seam with `/citation-audit`.** That skill stops at "the reference
exists and the context fits"; this one used to stop at "the number matches".
A sentence that borrows a row from a cited paper and then explains what its
footnote mark means falls between the two: the number is right, the citation
is real, and the explanation can be entirely invented. It is checked here
(failure mode 8 of `references/protocol.md`) because the gloss is a claim about
evidence, and because a caption is the least-scanned text in a paper — an invented one survives
rounds of both audits.

## Reviewer Persona

Audits use persona **P2 (evidence-anchored, unscored)** from
[`../shared-references/reviewer-personas.md`](../shared-references/reviewer-personas.md):
fixed headings, every finding anchored to a specific location, and **no score or
accept/reject verdict**. A number invites arguing with the number; an anchored
finding is either confirmed or dropped by opening the file it points at.

## Core Principle

**Zero-context, fresh reviewer.** The auditor receives ONLY:
- Paper .tex files (the claims)
- Raw result files (the evidence)

It does NOT receive:
- ❌ EXPERIMENT_LOG.md
- ❌ EXPERIMENT_TRACKER.md
- ❌ AUTO_REVIEW.md
- ❌ NARRATIVE_REPORT.md
- ❌ Any executor summary or interpretation
- ❌ Any prior audit results
- ❌ Any conversation history

This is **stricter than reviewer-independence** — it's zero-context evidence audit.

## Workflow

### Step 1: Collect Files (Executor — Claude)

Locate paper and result files WITHOUT reading or interpreting them.

**Paper files** (claims) — paths shown relative to the shell's working
directory so you can find them with `ls`; when writing them into
`audited_input_hashes`, use paths relative to the paper dir (no `paper/`
prefix) per the "Submission Artifact Emission" section below:
```
paper/main.tex                # → hash key: main.tex
paper/sections/*.tex          # → hash key: sections/*.tex
paper/tables/*.tex (if separate)   # → hash key: tables/*.tex
```

**Result files** (evidence):
```
results/*.json, results/*.jsonl, results/*.csv, results/*.tsv
outputs/*.json, outputs/*.csv
wandb-summary.json (if exists)
**/metrics.json, **/eval_results.json
**/config.yaml, **/args.json (experiment configs)
```

**Source files** (evidence for anything the paper reprints from another
paper — published rows, footnote marks, bin names, split names). Pass the
sources themselves, not our notes about them:
```
docs/reference/**/*.tex     # full text of the benchmarks/systems we quote
```
Without these, failure mode 8 cannot be checked at all: the reviewer has no
way to tell a transcribed gloss from an invented one. A paper that reprints
no external row needs none of these.

**Each borrowed number's provenance record names the arXiv version and its
date**: one id's v1 and v2 can carry entirely different tables. A note on a
collected source opens with `arXiv id + vN + date`, and every cell of the
provenance table carries its version. A number audit and a citation audit only
check that the number is in the source we stored, not which version that is; a
record without the version means downloading the sources again the next time
someone asks. When a reviewer says a number is not in the cited paper, check the
versions before anything else: `curl arxiv.org/abs/<id>` for the submission
history, then `curl -sL arxiv.org/e-print/<id>vN | tar` per version and grep the
table, to tell a wrong number from a reviewer reading an older version. The
second case is the reviewer's problem (user ruling 2026-09-25): no footnote, no
change to a table header or caption, no change to the bib entry's version; only
the provenance record notes which version has the number. Answer the reviewer
and leave the paper as it is (an edit made that day to a header, a caption and a
section was reverted whole).

**Configuration files, one set per reported configuration** (evidence for
failure mode 12). A paper that runs on more than one backbone, or under more
than one protocol (full / reduced precision, augmentation on / off, with / without an
auxiliary input), has one deployed configuration per cell. For EACH one pass
the training config of every module it trains (yaml / argv) and the `meta.json`
of one product it produced. Passing only the headline backbone's configs is
how a second backbone's different loss goes unseen: its departures table cell
reads "soft-label KL", nothing numeric to mismatch, and the method
section's CE equation is never set beside it.
```
configs/**/<deployed module>.yaml      # per backbone, per module
outputs/**/<one product per config>/meta.json
```

**Exclude** (no summaries, no interpretations):
```
EXPERIMENT_LOG.md, EXPERIMENT_TRACKER.md, AUTO_REVIEW*.md
NARRATIVE_REPORT.md, PAPER_PLAN.md, findings.md
Any .md file that is an executor-written summary
Our own .md notes ABOUT a cited paper — pass its .tex, not the note
```
A project whose result pages are the source of truth (`docs/eval_res/*.md`)
passes them as the first layer and the products under `outputs/` as the second.
A remark there about what the manuscript should say is not evidence; only its
data, protocol and computed tests are.

### Step 1b: Prove float = SSOT mechanically first (Executor — Claude)

Only where the paper's tables and figures are **generated** from an SSOT by
scripts (this repo's `paper/scripts/tab_*.py` / `fig_*.py` pattern). Skip when
floats are hand-authored.

Regenerate every float and diff it against what is committed:

- tables → the emitted `.tex` must come back **byte-identical**;
- figures → the PDFs differ in metadata on every rebuild, so compare
  **rendered pixels** (`pypdfium2`, `scale=3`, hash the bitmap), not bytes.

A clean diff retires the whole staleness class — "the float was built from an
older SSOT" — in one command, for every float at once. Restore any float whose
rebuild was metadata-only so the diff you hand on is the real one.

**Then say so in the protocol's "What is already proven"**, which points the
reviewer at what a diff cannot reach: the *prose* of the captions and the
*provenance* of the arms (modes 8–11). Without this the reviewer spends its budget re-deriving cells
that a diff already proved, and the caption sentences — the least-scanned text
in the paper — get the leftovers. A byte-identical table is not a correct
table: its caption can still misdescribe what the column is.

### Step 1c: Sweep for errata the paper never received (Executor — Claude)

Result pages get corrected after the paper quotes them. An erratum that says
"the paper's sentence X does not hold" is invisible to a zero-context reviewer
(it reads raw files, not our notes) and to a delta audit (the paper line did
not change). Before launching the reviewer:

```bash
grep -rn -E '稿面|稿里|稿子|稿件|paper|app:|sec:|tab:|fig:|§' docs/eval_res --include=*.md \
  | grep -E '不成立|要删|要改|待改|该改|没改|写错|有误|勘误|erratum|does not hold|stale|flagged'
```

For each hit, grep the clone for the sentence it names. Still there ⇒ a
confirmed finding of this round, `stale_erratum`, reported without asking the
reviewer. (2026-09-25: the prune-mag50 result page recorded that the two
arms did NOT share a LoRA init; `app:sparsity` still said "from the same
initialization".) Do not pass the erratum text to the reviewer: that would
break zero-context.

### Step 2: Fresh Reviewer Audit (Codex — NEW thread, no reply)

**CRITICAL: Use `mcp__codex__codex` (new thread), NEVER `mcp__codex__codex-reply`.** Every run must be a fresh context.

**A whole paper goes out in slices.** Build a directory that holds only the
material: `paper/` (a `git archive` of the draft), symlinks to the result pages,
products, configs, scripts and source papers, and empty `slices/ ledger/ reports/`.
Copy `references/protocol.md` there as `PROTOCOL.md` and fill in the project's
paths; it holds the failure modes (1–16, cited by number on this page), the steps
and the output format. Cut the sentences to check with
`scripts/changed_sentences.py` (whole draft, or `--since` an earlier commit for
only what differs), one slice per section, 50–100 sentences each, and start one
fresh reviewer per slice with the one prompt below. One more reviewer gets the
slice name `whole`: modes 10–14 need the entire paper in one view.

> Resolve this reviewer slot first; the following is the `backend=codex` example.

```
mcp__codex__codex:
  config: {"model_reasoning_effort": "max"}
  prompt: |
    You are a paper-to-evidence auditor. You have ZERO prior context about
    this research. Work in <absolute path of the material directory>. Read
    PROTOCOL.md there in full and follow it exactly. Your slice is <N>
    (slices/<N>.tsv). Write ledger/<N>.tsv and reports/<N>.md, and return
    the report text as your final message.
```

### Step 3: Write Report (Executor — Claude)

Parse the ledgers and reports and write `PAPER_CLAIM_AUDIT.md`. The reviewers give no
verdict: it follows from the statuses by the decision table at the end of this page.

```markdown
# Paper Claim Audit Report

**Date**: [today]
**Auditor**: Codex (default model) max (fresh zero-context thread)
**Paper**: [paper title from tex]

## Overall Verdict: [PASS | WARN | FAIL]

## Claims Verified: [N total]
- exact_match: [count]
- rounding_ok: [count]
- ambiguous_mapping: [count]
- missing_evidence: [count]
- mismatch: [count]

## Issues Found

### [FAIL/WARN] Claim #N: [description]
- **Location**: Section X / Table Y / Figure Z
- **Paper says**: "..."
- **Evidence shows**: ...
- **Status**: [status]
- **Fix**: [specific correction needed]

## Recipe matrix (failure mode 12)

| Method statement (file:line) | Config A | Config B | ... | Scoped in prose? |
|---|---|---|---|---|

## Disclosure ledger (failure mode 13)

| # | Location | Sentence | Class | Contradicted by / undermines | Also stated at | Delete? (recommendation) |
|---|---|---|---|---|---|---|

## All Claims (detailed)

| # | Location | Paper Value | Evidence Value | Status |
|---|----------|-------------|---------------|--------|
| 1 | Table 2 | 85.3% | 85.28% | rounding_ok |
| 2 | Abstract | "15% improvement" | 12.8% | number_mismatch |
| ... |
```

Also write `PAPER_CLAIM_AUDIT.json` for machine consumption.

### Disclosure ledger: delete what stands alone, ask about the rest

A ledger row is a passage in which the paper exposes its own weakness: a caveat,
a limitation, a disclosed departure, a comment on a losing cell, a row that
exists only to show where the method falls short. Sort the rows in two
(user 2026-11-20: 「暴露缺点的应该汇报, 问 user 要不要删」, then
「删掉后别处主张不受影响 直接删」):

- **Stands alone: delete it, then report.** A prose sentence or clause stands
  alone when nothing else in the paper needs it: no other sentence, caption,
  table row or figure part is explained or defined only by it, no pointer from a
  part of the paper that cannot change cites it, and no remaining claim becomes
  false or loses its scope without it (a disclosure that scopes "the same
  recipe" or "every benchmark" does not stand alone). Delete exactly the
  passage, leave the numbers in their table or figure, sweep for orphans (a
  "this variant" or "there" that pointed at it), and list each deletion in the
  report with the passage quoted verbatim.
- **Anything else: ask.** A table row or cell, a figure part, a caption clause,
  a passage that explains a row that stays, a protocol or provenance disclosure:
  quote it verbatim, fill *Also stated at* with every other place that reads the
  same fact (deleting one copy leaves the others), and put the question to the
  user per row, delete or keep, with your recommendation. Do not delete, soften
  or rewrite these before the user answers.

Never add a new caveat to cover a finding. A passage the user keeps stays as
written. A row classed *contradicted* is also a factual conflict: the conflict
is fixed whatever the user answers. `/research-review` handles the
weakness-exposing passages its reviewer anchors on under this same rule.

### Step 4: Print Summary

```
📋 Paper Claim Audit Complete

  Claims verified: 24
  exact_match:     18
  rounding_ok:      3
  ambiguous:         1
  ⚠️ mismatch:      2

  Overall: ⚠️ WARN

  See PAPER_CLAIM_AUDIT.md for details.
```

## Delta rounds do not replace a whole-paper pass

A delta round audits changed lines. Modes 12–14 and Step 1c find facts that
sit in UNCHANGED lines and go wrong because something else changed: a result
page's erratum, a second backbone's config, a caption elsewhere. Run them
over the whole paper on every round, even when the number audit is
delta-only. (Thirteen rounds, all number-centric and eleven of them delta,
never set the second backbone's "soft-label KL" cell beside the method
section's cross-entropy equation.)

At most two rounds per pass: the second checks only the sentences the first
round changed.

## When to Run

1. **After `/paper-write`** — first check before improvement loop
2. **After `/auto-paper-improvement-loop`** — recheck if improvement loop changed numbers
3. **Before submission** — final verification

## Integration with Other Skills

### Read by `/auto-paper-improvement-loop` (if exists)

```
if PAPER_CLAIM_AUDIT.json exists:
    read mismatched claims
    fix them as priority items in the improvement round
```

### Advisory, Never Blocking

Same pattern as `/experiment-audit`:
- `PASS` → continue normally
- `WARN` → print warning, continue, flag draft as "check numbers before submission"
- `FAIL` → print alert, continue, but do NOT mark as submission-ready

## Render HTML view (auto, when `RENDER_HTML = true`, default)

After writing `paper/PAPER_CLAIM_AUDIT.md` and `paper/PAPER_CLAIM_AUDIT.json`, invoke `/render-html` on the audit report so the user has a readable HTML view of the verdict + per-claim breakdown:

```
/render-html "paper/PAPER_CLAIM_AUDIT.md" --json "paper/PAPER_CLAIM_AUDIT.json"
```

Uses **full Codex review gate** (audit-class artifact — render-fidelity check matches the skill's existing zero-context cross-model audit invariant). Output lands at `paper/PAPER_CLAIM_AUDIT.html` with embedded source SHA256 and a `.review.json` sidecar carrying the render verdict.

**Non-blocking**: if `/render-html` fails (helper missing, Codex MCP unavailable, file write error), log the failure and treat the skill as complete — the JSON + MD verdict files are the canonical outputs; the HTML view is a convenience for human readers.

Skip if `RENDER_HTML = false` is set in the project's `CLAUDE.md` or passed as `— render html: false`.

## Key Rules

- **Fresh thread EVERY run.** Never use `codex-reply`. Never carry context.
- **Zero executor interpretation.** Only file paths. No summaries.
- **Only raw results.** No EXPERIMENT_LOG, no AUTO_REVIEW, no human summaries.
- **Rounding rule.** Only standard rounding to displayed precision. 84.7% → 84.7% or 85% is OK. 84.7% → 85.3% is NOT OK.
- **Cross-model.** Reviewer must be a different model family from executor.
  When the caller names a same-family reviewer, run it and record that in
  `reviewer_model`; do not switch backends on your own.
- **A fix reaches every copy.** Correcting a claim, a number or a gloss in the
  `.tex` fixes one copy; figures, generator strings, data files, published pages
  and appendix pointers hold the others: `../shared-references/claim-copies-sweep.md`.

## Review Tracing

After each `mcp__codex__codex` or `mcp__codex__codex-reply` reviewer call, save the trace following `shared-references/review-tracing.md` (Policy C — forensic; never silently skip). Use `save_trace.sh` (resolved per the chain in `shared-references/integration-contract.md` §2) or write files directly to `.aris/traces/<skill>/<date>_run<NN>/`. Respect the `--- trace:` parameter (default: `full`).

## Submission Artifact Emission

This skill **always** writes `PAPER_CLAIM_AUDIT.json` and `.md`, regardless of
caller or detector outcome. They go to `paper/` when a pipeline reads them there
(`/paper-writing`, `verify_paper_audits.sh` and the other callers look only at
`<paper-dir>/PAPER_CLAIM_AUDIT.json`) or the project has no audit folder. Otherwise
they go to the project's audit folder, one directory per pass named
`<date>_<draft commit>`, with the keys `audited_commit` and, once fixed, `fixed_in`.

A detector-negative run (paper has no numeric
claims) emits verdict `NOT_APPLICABLE`; a paper-with-numeric-claims-but-no-
raw-results run emits `BLOCKED`. Silent skip is forbidden — `paper-writing`
Phase 6 and `verify_paper_audits.sh` both rely on this artifact
existing at a predictable path.

The artifact conforms to the schema in `shared-references/assurance-contract.md`:

```json
{
  "audit_skill":      "paper-claim-audit",
  "verdict":          "PASS | WARN | FAIL | NOT_APPLICABLE | BLOCKED | ERROR",
  "reason_code":      "all_numbers_match | rounding_drift | missing_raw_results | ...",
  "summary":          "One-line human-readable verdict summary.",
  "audited_input_hashes": {
    "main.tex":                              "sha256:...",
    "sections/5.evidence.tex":               "sha256:...",
    "/abs/path/to/results/run_2026_04_19.json": "sha256:..."
  },
  "trace_path":       ".aris/traces/paper-claim-audit/<date>_run<NN>/",
  "thread_id":        "<codex mcp thread id>",
  "reviewer_model":   "<the model that actually ran (reviewer-routing.md)>",
  "reviewer_reasoning": "<resolved — the effort that actually ran (target: max)>",
  "generated_at":     "<UTC ISO-8601>",
  "details": {
    "total_claims":   <int>,
    "mismatches":     [ ... per-claim issue records ... ],
    "result_files":   [ ... raw files consulted ... ]
  }
}
```

### `audited_input_hashes` scope

Hash the **declared input set** passed into this audit invocation — i.e. the
exact `.tex` files and raw result / config files this run read — not a
repo-wide union and not the reviewer's self-reported subset. If a caller
passed only `main.tex` + a single result file, hash those two files and no
others. The external verifier rehashes these entries; any mismatch flags
`STALE`.

**Path convention** (must match what `verify_paper_audits.sh`
expects): keys are **paths relative to the paper directory** (the arg
passed to the verifier) for in-paper files — so `main.tex`, not
`paper/main.tex` — and **absolute paths** for out-of-paper files such as
external `results/` dirs. The verifier resolves relative entries via
`os.path.join(paper_dir, key)`; prefixing with `paper/` produces
`paper/paper/main.tex` and false-fails as STALE.

### Verdict decision table

| Input state                                           | Verdict          | `reason_code` example |
|-------------------------------------------------------|------------------|-----------------------|
| No numeric claims detected in paper                   | `NOT_APPLICABLE` | `no_numeric_claims`   |
| Numeric claims detected, no raw result files found    | `BLOCKED`        | `no_raw_evidence`     |
| All claims reconcile to raw data                      | `PASS`           | `all_numbers_match`   |
| Minor rounding drift only, no material mismatch       | `WARN`           | `rounding_drift`      |
| Any material mismatch (wrong number, config mismatch) | `FAIL`           | `claim_mismatch`      |
| A gloss of a borrowed row or mark the source does not support | `FAIL`   | `source_gloss_unsupported` |
| Two floats describing one cell incompatibly            | `FAIL`           | `cross_float_conflict` |
| A float typeset but never referenced                   | `WARN`           | `orphan_float`        |
| A general method statement false for a reported configuration | `FAIL`   | `recipe_nonuniform`   |
| A paper sentence a result-page erratum retracted (Step 1c) | `FAIL`       | `stale_erratum`       |
| One fact stated incompatibly in two places             | `FAIL`           | `same_fact_divergent` |
| "Significant" or a direction its family's corrected test does not support | `FAIL` | `significance_mismatch` |
| Disclosures that are only provenance-mix / self-undermining | `WARN`      | `disclosure_ledger`   |
| Reviewer invocation failed (network / malformed)      | `ERROR`          | `reviewer_error`      |
