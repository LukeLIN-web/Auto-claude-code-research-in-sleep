# Sweeping every copy of a changed claim

Read when a claim, a number, a term, a borrowed gloss or the paper's deployed
(headline) configuration changes, and when a sentence, table or figure is
deleted. Callers: `paper-claim-audit` (fixing a finding), `paper-prose-tighten`
(class 13, copies that disagree), `paper-table-craft`, and any edit that
changes what the paper says.

## A claim has several copies; editing the `.tex` fixes one

Text inside a figure is out of reach of `grep *.tex`, and Figure 1 is the first
thing a reviewer reads: a figure that contradicts the body is flagged as
critical. Close every claim edit with, besides a grep over all `.tex`:

1. `pdftotext figures/*.pdf -` and search each figure for the key terms
   (numbers, units, term names); this also catches term drift (the figure still
   uses the old name).
2. Grep the figure scripts' **string constants**: they are the source of record
   for a vector figure.
3. A hand-made raster figure with no script: paint the line out with PIL in the
   panel's background colour. Back the original up in a scratch directory, never
   in `figures/` (it would be pushed to the web editor), and ask the author to
   re-export it when you hand the work over.
4. Data files (JSON) often carry the same sentence in a field such as `_source`.
   Change the caption without changing the data file, and the next figure build
   reads the old sentence back.
5. A table generator's caption string and its comments, and a figure script's
   docstring. A docstring may hold the reason for a user ruling: the ruling stays,
   only the reason is corrected.
6. The appendix prose.

## Before writing "the benchmark has no X"

Check the source of record first, and tell two things apart: the benchmark did
not publish the data, or our artifacts did not record it (the second can often be
recomputed from existing artifacts with no GPU).

- Why: a claim of unavailability closes a whole line of analysis. Nobody computes
  something that "does not exist", so it costs more than a wrong number: a wrong
  number is caught by review, a false "none" only makes people go around it.
- How: ① on seeing or before writing "there is no X", grep the benchmark's raw
  annotation files and our data directories for that kind of field; ② replace
  the sentence with the precise one; ③ when a recomputed value enters the source
  of record, have the script first assert that it shares source and key with the
  settled accuracy, so no second authority is created.

## Deleting a sentence from the body: sweep the appendix's pointers

The label still exists, so `\ref` still resolves and the build has no warning;
only someone following the pointer finds the target gone. List every appendix
pointer with `grep -o '\\S\\ref{sec:[a-z_]*}'` and confirm the section pointed at
still holds that sentence. If it does not, write the fact into the appendix in
place (the appendix is where numbers live) rather than leave a dangling pointer.
Likewise a pointer must land on the reading that actually supports its sentence:
the table pointed at (perhaps over another subset) can support the opposite
direction. A `\ref` that only the deleted text cited becomes an orphan: check it.

## Deleting a table or a figure: sweep the nouns it introduced

An orphaned term is harder to find than an orphaned `\ref` (no warning, no odd
grep). `grep -o` each `\emph{}`, `(ABBR)` and coined column header of its caption
across the whole paper: deleted only at zero hits. Handle a section title that
uses the word as its organising idea, and a generator that still reads it, in the
same edit.

## Changing the deployed (headline) configuration: sweep what says "current"

Here the sweep is not for copies of one sentence but for everything that names
the current configuration. A migration's owner watches for the new numbers to
appear, and none of the following raises an error when the old numbers go stale;
a fingerprint gate checks only that an artifact is consistent inside itself, not
which one is deployed:

1. "current" / "deployed" labels and "use X instead" pointers in result pages
   and indexes;
2. our row in comparison tables: new numbers can reorder the table, and a row
   note ("above <baseline>") can turn false on the spot;
3. the non-answer columns of a derived TSV (a refresh script may replace the
   correctness column only, leaving ground-truth columns such as length or
   duration from the old run);
4. figures and statistics derived from the TSV: not rerun, they belong to a
   different generation than the main table;
5. a configuration of the same name in another table, perhaps anchored on the
   old artifact;
6. an appendix analysis that quotes the old deployed number as the reported
   score: the number cannot be swapped, only its framing restated or the
   analysis recomputed;
7. the method section itself (equations, symbol definitions, the algorithm box,
   the reproduction configuration table, comments in the architecture figure):
   it reads no JSON, so no fingerprint gate and no TSV mtime comparison reaches
   it;
8. scripts that plot by column name: swapping the artifact refreshes values but
   not names, and a figure silently plots another configuration; after the
   migration grep the column names script by script.

How: after the migration grep `current|deployed|headline|<main table label>`
across the docs once, then compare the TSV's mtime with its downstream files
(data JSON, the figures in the clone).

**When only one benchmark's deployed configuration changes, sweep by
generator**: `grep -l <bench> <scripts dir>/*.py`, follow each hit's
predictions path (or `_source`) down to the exact run it reads, and set it beside
the new configuration's artifact. A generator still reading the old
configuration is either rebuilt (a no-GPU join is fine; a GPU rerun is not) or
the paper says it reads an earlier run. Rebuilt numbers can overturn a sentence
(an interval that included zero no longer does): reread the related sentences.
