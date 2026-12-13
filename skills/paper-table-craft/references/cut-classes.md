# paper-table-craft: cell-level cut classes (T1–T9)

Read when a table's cells have turned into sentences or a printed number cannot be traced, before cutting (procedure step 3).

When a table has grown prose, these are the shapes, in descending yield.

| Class | Shape | Fix |
|---|---|---|
| **T1 Narrated cell** | a `so that…` / `which…` clause hanging off a value: `every training sample fits one tile (median extent well under its size), so a training forward has the form of one deployed forecast step` | keep the value, drop the clause — then grep the method section, which almost always already says it |
| **T2 Provenance assurance** | `step 1500, selected by a pre-specified stopping rule inside epoch 2`; `step 1200, the run's endpoint`; `winner's hash frozen to disk before any test number was computed` | a checkpoint's *identity* is configuration and stays as a bare value; how it was chosen, and what it was **not** chosen by, goes |
| **T3 Pointer row** | `leakage and duplicate probes pass every pre-registered gate (details in the text below)` | delete the row; the text below is right there |
| **T4 Sub-slice bookkeeping** | a second bound on a subset hung off the main bound (`$V\leq0.037$ … ; $\leq0.008$ on the 2,918 training molecules`) | the main bound is the constraint |
| **T5 False pivot in a cell** | `assigned from the labelled events' empirical onset-time law (rank-matched quantiles), not drawn uniformly` | delete from the pivot on |
| **T6 Split pair** | `Positive-label share` / `Negative-label share`; `Target` / `Loss masking` | one row |
| **T7 Deployed-vs-training disclaimer** | `The deployed pruning mask (k channels per layer) is not retrained on` | a protocol fact the method section states in its own voice; keep it there, not in a cell |
| **T8 Another table's rows** | a results table reproducing the five external-reference rows of the main table verbatim, marks and all | one table owns a comparison: drop the reprinted rows and let the prose point at the host table; a row that stays copies its numbers, never `see Table N`. The duplicate is invisible from either table alone — it is `paper-prose-tighten`'s class 7 with floats instead of paragraphs |
| **T9 Untraceable number** | `Top 31.4% by score`, where 31.4 was solved so that two sets come out the same size; `412 of 1,000` in a cell; `31.40%` beside whole percents | a solved value becomes the rule that fixes it (`as many as the kept frames`); a count pair becomes the one number the column is about; digits follow the neighbours. A setting the authors chose keeps its value, and the prose beside the table says why (user 2026-11-27 「不要出现这种乱七八糟的数字」) |
