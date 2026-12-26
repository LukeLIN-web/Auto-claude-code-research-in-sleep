# Numeric forensics — are the table numbers internally possible?

Used by Step 4.5 of `/peer-review`. The question is narrow: **do the reported
numbers satisfy the arithmetic that real computed results satisfy by
construction?** Looking at whether numbers "seem random" tells you little,
because random generators pass digit tests. Constraints are the useful test:
an invented table breaks them easily, and an author who fills cells by hand
rarely thinks to satisfy them.

All checks run locally with `numeric_forensics.py` on numbers you type in
from the PDF. Nothing is sent anywhere, so Step 0 does not limit this step.

## What to check, in order of strength

| Check | Constraint | Where it applies | Command |
|---|---|---|---|
| Count reconstruction | a percentage over N items must be k/N for an integer k, and stated differences ("loses 220 answers") must equal the difference of those k | accuracy over a stated N; per-split accuracies that must add up to the total | `counts --n N PCT…` |
| Granularity (GRIM-style) | a rate over N items is a multiple of 1/N; a score where ties count 0.5 is a multiple of 0.5/N | pass rates, win rates, human-preference %, bootstrap CI endpoints of those | `grain --n N [--step 0.5]` |
| Rank sums | mean ranks of K systems ranked jointly sum to K(K+1)/2 | human / LLM-judge ranking tables | `ranksum --k K` |
| F1 bound | macro F1 ≤ harmonic mean of macro P and macro R (Jensen). Micro F1 equals it exactly | any table reporting P, R and F1 side by side | `fbound P,R,F…` |
| Identical configurations | two rows that describe the same model and setting (the default row of an ablation, a scale sweep, the main table) must match digit for digit | ablation default vs main table; one sweep point vs another table | by eye |
| Totals | split counts sum to the total; percentages of a whole sum to ~100; stated deltas and relative gains match their operands | dataset statistics, "X% relative improvement" in the abstract | by hand |
| Last digits | uniform last digits (χ², df 9) | ≥ 50 hand-reported numbers | `digits` — weak; only catches numbers typed by hand |
| Too smooth | every metric monotone across every sweep point, single seed, no noise at all | scale / resolution / frame-rate / weight sweeps | by eye; a weak signal only, never a finding on its own |

Read N from the paper (the evaluated subset, the number of judgments, not
the dataset size). Use the decimals as printed. When N is not stated, say so
and skip; do not guess N to make a value fail.

```bash
S=<skill>/numeric_forensics.py
python3 -I "$S" counts --n 10000 71.23 68.91        # → integer counts behind each %
python3 -I "$S" grain  --n 300 41.67 88.33           # pass rates over 300 items
python3 -I "$S" grain  --n 600 --step 0.5 62.25      # win rate, ties = 0.5, 600 judgments
python3 -I "$S" ranksum --k 4 1.85 2.40 2.95 2.80    # four systems ranked jointly
python3 -I "$S" fbound 41.30,38.60,39.10             # P,R,F per row
```

A FAIL is first a check on your own reading: wrong N, ties scored 0.5,
values averaged over channels, a CI from a resampling unit other than the
one you assumed. Re-read the protocol before writing anything.

## Other tools, and when they apply

| Tool | What it adds | Use here? |
|---|---|---|
| [Anti-Autoresearch](https://github.com/wanshuiyin/Anti-Autoresearch) (`/integrity-forensics`) | full sweep, 46 patterns, LLM auditors | only if Step 0 allows sending the paper to an external model; its deterministic `tools/check_stat_consistency.py` (GRIM / GRIMMER / statcheck) and `check_numeric_consistency.py` (stated deltas) run locally but need its claim ledger, built from LaTeX source |
| [academic-integrity-skill](https://github.com/1anj/academic-integrity-skill) | image reuse, blot / gel splicing, microscopy and flow-plot duplication | papers with experimental images (biomedical, materials); local scripts |
| statcheck | recomputes p-values from reported test statistics | papers that report t / F / χ² with df |
| TAB-AUDIT (arXiv 2603.19712) | likelihood-based detection of LLM-fabricated tables | research method, not a tool; do not cite it as a check you ran |

## Reporting

- Record every check and its result in `CHECKS.md` (what N, which table,
  pass / fail), including passes. A clean result is evidence too.
- A pass is never written into the review as "the numbers are genuine".
  Numbers can be consistent and still come from the wrong data or a bug.
- A failure that survives re-reading goes into the review as a **question**
  with its anchor ("Tab. 4 reports 52.50% over 300 items, which is not k/300
  for an integer k; could the authors check N or the value?"). The review
  never uses the words fabrication or misconduct.
- Several independent failures that point the same way, or a failure in
  a headline number, go to the AC in the confidential comment as well, with
  the arithmetic, and the user decides. Suspected misconduct is the venue's
  call, not the reviewer's.
