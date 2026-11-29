# Artifacts: which file holds what

Read at Phase 0, and before creating any file in the rebuttal directory, regenerating a derived view, or recording a posted comment.

The response text is **authored in exactly one place** — the canonical file(s) for the active `VENUE_MODE`. Every other representation is a **derived view**: regenerated mechanically from its source whenever the source changes, and never hand-edited. All edits (internal revise rounds, stress-test fixes, follow-ups) land in the canonical file. Do not create any response-bearing file outside this table.

The rule covers **measurements** of the response, not only its text. Character counts, word counts and per-file lengths are derived facts that own no file: measure them at the moment a decision depends on them, and let the number die with the check. A count written into any document is wrong as soon as the response is edited, and whoever reads it next — including you on resume — will take it for fact.

| File | Mode | Role |
|---|---|---|
| `REBUTTAL_STATE.md` | both | canonical — phase, venue rules, round, stress-test verdicts. Never record anything measurable from the response files (character or word counts, per-file lengths) |
| `REVIEWS_RAW.md`, `FOLLOWUP_LOG.md` | both | canonical — verbatim reviewer text |
| `ISSUE_BOARD.md` | both | canonical — atomized concerns |
| `STRATEGY_PLAN.md` | both | canonical — themes, response modes, budgets |
| `REVISION_PLAN.md` | both | canonical — promised paper edits (checklist) and the internal log of errors no reviewer raised |
| `REBUTTAL_DRAFT.md` | single_document | **canonical response text** — the only authored copy; over-limit material inline, marked `[OPTIONAL — cut if over limit]` |
| `PASTE_READY.txt` | single_document | derived — `REBUTTAL_DRAFT.md` minus `[OPTIONAL]` blocks, markdown stripped, exact character count |
| `Reviewer_<ID>_response.md` | per_reviewer_thread | **canonical response text** — one self-contained file per reviewer; each file IS the paste target for its thread (no aggregate draft, no `PASTE_READY.txt`) |
| `SETUP_METRICS_BLOCK.md` | per_reviewer_thread | canonical — shared setup/metrics text; the copies embedded in reviewer files are derived inclusions (the one sanctioned duplication): edit only the block, then re-propagate to every reviewer file that embeds it |
| `General_Response.md` | per_reviewer_thread, optional | **canonical response text** — one comment addressed to all reviewers; the paste text sits between `<!-- PASTE -->` and `<!-- /PASTE -->` |
| `Reply<N>_<ID>.md` | both | **canonical response text** — the round-`<N>` reply to reviewer `<ID>` ([round2-replies.md](round2-replies.md) § 2–§ 5), one posted comment; the paste text sits between `<!-- PASTE -->` and `<!-- /PASTE -->` |
| `Nudge<N>_<ID>.md` | both | **canonical response text** — the `<N>`-th nudge to reviewer `<ID>` ([round2-replies.md](round2-replies.md) § 6), one posted comment; the paste text sits between `<!-- PASTE -->` and `<!-- /PASTE -->` |
| `Closing_Notes.md` | both | **canonical response text** — the closing notes ([posting-and-endgame.md](posting-and-endgame.md) § 2a–2c), one `<!-- PASTE -->` region per note |
| `AC_Note_<ID>.md` | both | **canonical response text**, readers Area Chairs only — a confidential note to the AC about reviewer `<ID>` ([round2-replies.md](round2-replies.md) § 6, [misconduct-reporting.md](misconduct-reporting.md) § 4), one posted comment; the paste text sits between `<!-- PASTE -->` and `<!-- /PASTE -->` |
| `MCP_STRESS_TEST_round<N>.md` | both | canonical — verbatim stress-test transcripts (Phase 6, [stress-test.md](stress-test.md)) |
| `wording/<UTC timestamp>/ledger-<ID>.md`, `edits-<ID>.md` | both | canonical — blind-read ledgers and the editor's change list of the wording pass (Phase 6.5, [wording-pass.md](wording-pass.md)); findings, dispositions and before/after sentences only |
| `posted_<date>/POSTED_COMMENTS.md` | both | derived, read-only — every posted comment as posted (text, character count, sha256, time), appended by `scripts/freeze_posted.py` when the user reports the comment posted; the only form of the posted record, never one file per comment ([round2-replies.md](round2-replies.md) § 1) |
| `*.zh.md` | both, optional | derived — team-language translation of a canonical response file, synced by `scripts/collab_doc_sync.py` ([collaboration.md](collaboration.md)) |
| `MISCONDUCT_<ReviewerID>.md` | both, optional | canonical, internal — claim table behind a misconduct report ([misconduct-reporting.md](misconduct-reporting.md)); never pasted as is |
| `SUPPLEMENTARY_FIG_PDF/` | per_reviewer_thread, optional | derived — venue-compliant figure PDF (Phase 7, [posting-and-endgame.md](posting-and-endgame.md)); no response text |
| `*.html` | both, optional | derived — an HTML view of a canonical response file; regenerate it whenever that file changes |
| `COLLAB_DOC.md` (+ `collab_doc.json`) | both | the collaborator doc ([phase4-drafting.md](phase4-drafting.md) "Collaborator doc"): its board prose is canonical here; every draft and translation section between `<!-- DRAFT:<file> -->` markers is derived, rewritten by `scripts/collab_doc_sync.py`, which also pushes the doc to its HackMD note(s). `collab_doc.json` holds the note ids and the last-pushed hashes, never a token |

**Paste region.** In a follow-up file (`Reply<N>_<ID>.md`, `Nudge<N>_<ID>.md`, `Closing_Notes.md`, `AC_Note_<ID>.md`, `General_Response.md`) the text the user pastes sits between a `<!-- PASTE -->` line and a `<!-- /PASTE -->` line; a line ``Title field: `<title>` `` above the region carries the comment's title, and everything else outside the markers is notes for us (which comment it answers, the ruling behind it, whether it is posted). A response file without the markers is pasted whole. Count characters on the paste region only (`python3 <skill dir>/scripts/freeze_posted.py <file> --count`).
