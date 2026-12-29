# paper-polish: the report

Read by the owner after step 5b, before it writes the report.

In this order:

- (0) the author's parts (`inputs.md`, Frozen spans). A part the session edits itself: every change made there since the last polish, old → new, one line each; nothing waits for the user. A frozen part: every ledger line marked `【polish 时过】`, with its old text, new text and reason; the user keeps, reverts or rewrites each, and the line is then marked `polish 已过（user <date>）` (`../../research-paper-writing/references/contribution-list.md`)
- (1) structural findings and bugs from steps 1–2 (contradictions, number clashes): the owner checks each against its source, makes the recommended edit in the same round, before the last compile, and reports old → new. Only an item in a frozen author's part is left for the user to rule on (user 2026-12-01「这些小事全都你定， 我只负责 核心贡献 几条。」, 2026-12-22「这些措辞补啥的 都不问我, 直接按推荐」)
- (2) what the editor flagged but could not touch; the writing-rule violations outside prose, each with its rule, place and the fix made
- (3) cuts by `/paper-prose-tighten` class, with the kept list
- (4) term fixes
- (5) rewrites by `rewrite.md` section (voice / cohesion / clarity / merge)
- (6) rejected edits and why, and runts left for the user
- (7) the suggested-experiments table below.

No "% shorter" headline. Each item of (1) and (2) quotes its sentence and gives the replacement text, one per option when the user must choose; mark the option you recommend and say in a clause what differs between the options. An item with no text to offer is not listed. A caption that names fewer results than the text (one significant cell, one benchmark, where the text names more) is not a finding: a caption states only the most important one (user 2026-11-22). A caption that contradicts the text, or claims a significance or scope its evidence does not support, is a finding.

**Suggested experiments** (user 2026-11-15). The report ends with one table. It has one row per finding from (1) or (2) that needs new evidence, not new wording. Typical cases:

- a claim whose table cell is missing, or rests on fewer episodes or tasks than the table says;
- a gain or speedup credited to one component when two changed between the compared rows;
- a comparison across different training data, pools or protocols when a matched one is possible.

| Finding | Experiment | What it decides | Cost | Status | Zero-cost alternative |
|---|---|---|---|---|---|
| where, in one line | the smallest run that settles it, holding everything else fixed | which sentence stays, changes or goes, under each outcome | GPU-hours and API spend, from a measured per-episode or per-step rate when one exists | already run (point to the result), queued, or new | the rewrite that holds on the evidence already in hand |

A finding that wording alone can fix gets no row. The table only proposes. Nothing is launched; the user picks the rows.
