# paper-polish steps 1–2: blind read and reconcile

Read by the owner when step 1 starts; step 2 runs while the readers work. A caller that passed a ledger skips step 1 and starts at step 2; when that ledger already carries the step-2 dispositions (the rebuttal wording pass), step 2 is skipped too.

## 1. Blind read

If no ledger was passed: for a paper, the owner runs `/paper-jargon-pass` 第 0 趟 (zero reading), compiles, and runs `scripts/blind_pack.py` on the scope; it splits the scope into shares by that skill's 第一趟 rule for parallel readers. Spawn one reader per share in one message, each running 第一趟 with that skill's isolation on `pdf_pages.txt`, `figure_canvases.txt` and its own `in_scope-<k>.txt`, and writing `ledger-<k>.md` to `review-stage/jargon/<UTC timestamp>/` in the paper directory, or to the caller's directory. This is a Tier-2 static fan-out ([`fan-out-pattern.md`](../../shared-references/fan-out-pattern.md)): the readers only list stalls, the owner merges them, and without the Agent tool the readers run one after another. The editors of steps 3–4 fan out the same way.

While the readers run, the owner does the work that does not need the ledger: the numbers check of the in-scope sentences (step 2), the step-2 checkers, the unit split and the editor briefs.

## 2. Reconcile (owner)

Merge the readers' ledgers as `/paper-jargon-pass` 第一趟 says, then follow its 第二趟 「改之前先对账」 and B 组 paragraphs. The owner also runs that file's 血统词 grep here, on the in-scope lines only (the pattern in the `grep` block of `pass2-verify-rewrite.md`, over the scope file's text column: `cut -f1,2,5 <scope file> | command grep -iE '<pattern>'`); the readers catch this class only by chance and no editor runs it. A hit whose input difference the sentence does not state joins the ledger as an A 组 entry for step 4. Mark each ledger entry: report / C 组 → step 3 / A 组 term → step 4 / no change. A real mismatch is settled here, before the editors start: check which value the source has and correct the text to it (`report.md` (1)). Only one in a frozen author's part (`inputs.md`) waits for the user, and the rest of its unit goes on.

For a paper, also run the `research-paper-writing` checkers once here, before any edit: `research-paper-writing/scripts/check_draft.py` on the introduction and experiments `.tex`, `research-paper-writing/scripts/check_figures.py` on the entry `.tex`. A warning is a pointer, not a finding: read what it points at. One that holds in prose joins the ledger for step 3 or 4; one outside prose goes to step 5 (`check.md`). One pass is enough (user 2026-11-15): step 5 rejects any edit that adds a warning, so nothing is left for a second round.
