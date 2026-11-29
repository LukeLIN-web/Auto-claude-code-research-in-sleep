# paper-polish step 0: inputs

Read by the owner when step 0 starts.

- **Target**: paper sections (`sections/*.tex`, read from the compiled PDF for the blind read) or a reply file. For a paper, the scope is `scripts/polish_scope.py` against the commit the previous polish finished on, with the frozen rows deleted. Text is polished once; after it changes, only what changed is polished again.
- **Frozen spans** — copied unchanged by every step, listed by the owner before step 3:
  - quoted text: a reviewer's words, another paper's sentence, quoted revised-paper text;
  - every sentence a co-author wrote or edited in a shared draft (never reworded or deleted; mark it instead — `rebuttal/references/collaboration.md` § 4 has the convention);
  - wording the user ruled on verbatim;
  - in a paper: the abstract and contribution list, unless the user names them as in scope (`/paper-prose-tighten` class 13 reports, never edits, those);
  - in a paper: the Conclusion, unless the user names it as in scope; the editor lists what it would change there instead (user 2026-11-16「polish skill 不要改 conclusion」).
- **Page count** (the ruling and its first sentences are in `SKILL.md`). The polish merges no floats, moves nothing to an appendix, and shrinks no figure to save space. Short last lines are not a page fix: step 5b clears them because each one is a rule violation in its own paragraph. The same holds for every revision between polishes (user 2026-11-01「不用每次都改页数, 收紧页数可以最后一天再改.」): adding a figure, a table or a sentence never gives way to the page limit, squeezes no float and cuts no sentence to win a page back, and does not report an overflow or offer ways to fix it. The compile check covers only that the paper builds and its references and float numbers resolve. Page tightening is done once, on the last day before the deadline, with `/paper-float-compact`.
- **Overlay** (optional): a caller's file section whose rules win where they differ from the called skills — for example `rebuttal/references/wording-pass.md` § 3 and § 4.1. Pass the whole section; the editor reads it before the skills.
- **Ledger** (optional): a blind-read ledger the caller already produced. If given, step 1 is skipped.
- **Evidence** (user 2026-11-15「不是应该去核对吗」): the result files the text's numbers and scopes come from, and for a paper the table and figure generators and the draft's sources, read-only. The editor checks a fact there before an edit that needs it. Only the blind readers (step 1) are kept away from the evidence.
- **Writing rules** (papers): the rule files that can govern each unit's text. The owner lists them per unit when it writes the editor briefs; the list is in `editor-brief.md`.
