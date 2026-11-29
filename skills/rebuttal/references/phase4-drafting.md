# Phase 4: drafting the round-1 replies

Read at Phase 4, before writing or rewriting any answer of a round-1 reply, and wherever another file cites one of the rules below by name. File roles: [artifacts.md](artifacts.md).

Author the canonical response file(s) (see [artifacts.md](artifacts.md)):

- `single_document` — one `REBUTTAL_DRAFT.md`:
  1. Short opener — thank reviewers + 2-4 global resolutions
  2. Per-reviewer numbered responses — answer → evidence → implication
  3. Short closing — resolved / remaining / acceptance case
  - Material worth keeping but over the strict limit stays inline, marked `[OPTIONAL — cut if over limit]`. There is no separate "rich"/"strict" pair of drafts — the strict paste text is derived.

- `per_reviewer_thread` — one self-contained `Reviewer_<ID>_response.md` per reviewer:
  1. Brief acknowledgment of that reviewer's main thrust
  2. One section per W#/Q# (grouped as `**W1 + Q1**` when one answer covers both): the label, then the reviewer's original text quoted verbatim in a blockquote (copied from the raw review — never paraphrased; ellipsize only overlong passages), then the answer as `**A1:**`, `**A2:**`, ... (answer → evidence → implication)
  3. Optional shared experimental-setup paragraph (see "Reusable setup block" below)
  - Quoted review text counts toward the paste-box character limit — budget for it before drafting.
  - Each file must be readable standalone. No "see Reviewer X's response" references. No global opener. No aggregate draft on top of these files — run metadata (round, stress-test verdicts) goes in `REBUTTAL_STATE.md`. Per-file character counts do not: recount them from the files each time you need to check the limit.

**Rhetoric** — read [rhetoric.md](rhetoric.md) before drafting (user 2026-11-09: 「主要是学习各种话术. 怎么说服, 反驳」). It holds the answer shape (verdict-first, thanks opener, paragraph length), the persuading and refuting moves, and the anti-patterns the Phase 5 lints ([lints.md](lints.md)) check. The reader of every reply is the AC: what is answered with a promise instead of a number is what the meta-review lists as unresolved.

**Reusable setup block (per_reviewer_thread mode).**
If multiple reviewer-thread responses need the same experimental setup or metric definitions, write a canonical `SETUP_METRICS_BLOCK.md`. Reuse it consistently in each reviewer file that needs it. Target ≤ 150 words; expand only with genuinely reviewer-specific additions inline. Change-once-update-everywhere prevents drift across threads.

**Shared evidence across threads (per_reviewer_thread mode).**
When one result or analysis answers concerns from multiple reviewers, it appears at exactly one depth per thread:
1. **Primary thread** — the reviewer whose issue card owns the most direct ask. This file carries the full treatment: protocol sentence, key numbers, honest caveat.
2. **Every other thread** — a 1–2 sentence citation recomposed in *that* reviewer's framing, carrying only the number(s) that answer their specific ask. Write it fresh from the evidence doc; never transplant sentences from another reviewer file.

Self-contained means the reviewer can follow the response without opening another thread — not that every thread repeats the full result. Reviewers and the AC read all threads; near-verbatim repetition reads as boilerplate and burns each thread's character budget. The only sanctioned verbatim duplication across reviewer files is the `SETUP_METRICS_BLOCK.md` inclusion.

**Reviewer-defensive moves:**
- **Significance is defined once, in a Conventions line** (user 2026-11-13「开头定义一下 convention … 不要在正文中说不然很奇怪」). When a reply reports three or more significance statements or intervals, or a reply already defines one, its opening carries `**Conventions.** *Significant* means that the 95% bootstrap interval of a difference, resampled over <unit>, excludes zero.` (state the true resampling unit; add the draw count or a correction such as Holm only if the reply relies on it). The body then says "significant(ly)" and never repeats "the 95% … interval excludes zero"; bracketed intervals in tables may stay. If the opener is a co-author's text, the Conventions line is its own paragraph after it, in our colour.
- **Never expose a weakness** (user 2026-11-07: 「所有暴露缺点的都不提. 如果 reviewer 明确要了, 那给 user 定」). Nothing in a response file reveals a weakness of our work unless the reviewer explicitly asked for that exact thing. Weaknesses include: a metric or comparison a baseline (or a trivial reference such as a constant predictor) wins; a failed, inconclusive or negative rebuttal experiment; an error we found in our own paper, data or prompts; a caveat or limitation the reviewer did not raise; a model or variant we tried and dropped. Leave it out entirely — no figures AND no qualitative acknowledgment (no "trails", "lower than", "not as strong as", "however", "one limitation is" phrasing): report our own number, anchor comparisons on the metrics we win, and state the claim in positive scope terms ("the model's validated strength is X"), which requires no reference to the opponent. If the reviewer explicitly asked for it (the unfavorable number itself, the experiment that came out negative, the flaw they named), do not decide alone: mark the issue `needs_user_input`, put the options in `ISSUE_BOARD.md`, and write it only the way the user rules. Conceding is never an option ("Never concede").
- **Never concede** (user 2026-11-07: 「不能有任何让步」). No sentence in a response file, and no edit in a revised PDF, agrees that a criticism of our work is right, retracts or narrows one of our claims, adopts the reviewer's deflating term for it, credits our design to prior work, or admits a limitation, an error or an unfinished part. This holds even when the reviewer is right on a local point, and for the words alone ("we agree that the criticism holds", "we accept", "correct", "the reviewer is right", "we concede"), including apologies ("sorry for the misunderstanding", "we apologize", "we regret the confusion"), which concede and also tell the AC the reviewer misread. Agreeing with the reviewer's framing is not a concession and is encouraged ("we agree that X is a proxy for Y"; user 2026-11-14, [round2-replies.md](round2-replies.md) § 3); agreeing that a criticism of our work is right is one. Answer with what holds: the evidence we win on, stated in positive scope terms. A missing citation is answered with "we will cite X" and nothing more (「漏引的就说会引用就好了」): no admission that it was missing, no credit of our design to it. **Exception — a change the reviewer explicitly requested, answered in the reviewer's own word** (user 2026-11-09: 算「审稿人明确要求的修改，用他的原词回应」). When the review asks for a presentation change in so many words ("Please reconcile these descriptions", "clarify", "make consistent", "add"), the reply may report that change using the reviewer's verb: "Per your comment, we have reconciled the two descriptions … so the two places use the same wording." This answers the request; it is not a concession. It still never says the earlier text was wrong, an error, a mistake, incorrect or inconsistent; it quotes the revised text instead (rhetoric C16). Revision promises that add material (a table, a citation, a new result) stay; a promise that retracts or qualifies a claim is a concession and is not made. When the reviewer explicitly asked for a result that goes against us, the user still decides whether it is reported ("Never expose a weakness"), and the reply never frames it as a concession.
- **What "explicitly asked" covers** (user 2026-11-07). Read it off the issue card's `asked_for`, which comes from the raw text, never from a paraphrase. "Compare with X" makes the comparison with X mandatory, but leaves the metric to us. A metric we lose on is "asked for" only when the reviewer named that metric or granularity ("report rank correlation", "does it order the models correctly"). Before telling the user "the reviewer asked for Y", quote the sentence that asks for Y. If no sentence does, the losing number is an ordinary weakness: leave it out without escalating.
- **Choosing what to compare on** — once a comparison is mandatory, follow [comparison-rules.md](comparison-rules.md): one metric for every baseline in a reply, every win written (interval printed only when it excludes 0), no ties stated, no number that shows the flagship losing, words agree with numbers, and a weak number of ours is placed next to the best other methods reach on the same quantity ("Weak number → the best of the rest is weaker still", user 2026-11-09: 「如果说不好, 就写 别人的最好的也不如我们好」).
- **Limitations items are weaknesses.** When a reviewer lists Limitations (or asks that something "be stated explicitly"), answer each item on the merits exactly like a W#: 1-2 sentences of positive argument per item, grounded in numbers already in the response (framing like "Our position on each:"). Never reply with promise-to-revise phrasing ("will be written into the Limitations section", "becomes an explicit statement in the revised Limitations", "we will state in Limitations") — a promise-to-revise reads as conceding the point instead of defending it. The corresponding paper edit, if the author approves one, is tracked in `REVISION_PLAN.md` only and marked `unpromised`. Revision promises attached to W#/Q# answers ("We will add CIs to the per-region tables") remain allowed and stay future tense.
- If no strong evidence exists, say less not more
- **Answer friendly reviewers too.** Reinforce supportive framing.
- **Evidence > rhetoric.** Derivations and numbers over prose.
- **Don't waste space on unwinnable arguments.** Answer once, move on.

After authoring or changing a canonical draft, regenerate its derived artifacts per the Artifacts table ([artifacts.md](artifacts.md)) (`single_document`: `PASTE_READY.txt`).

**Collaborator doc.** Every rebuttal gets one once the first drafts exist: `rebuttal/COLLAB_DOC.md`, in the team's language, pushed to HackMD by `scripts/collab_doc_sync.py`. Before creating or changing it, read [collaboration.md](collaboration.md) § 9 (layout, derived drafts, one link, co-author edits on HackMD).

Also generate `rebuttal/REVISION_PLAN.md` — the **overall revision checklist**.

This document is the single source of truth for every paper revision promised (explicitly or implicitly) in the rebuttal draft. It exists so the author can track follow-through after the rebuttal is submitted, and so the commitment gate in Phase 5 (lint 3, [lints.md](lints.md)) has a concrete artifact to validate against.

Structure:

1. **Header** — paper title, venue, character limit, rebuttal round.

2. **Overall checklist** — one flat GitHub-style checklist, one atomic paper edit per line, each carrying its `issue_id`, target section, commitment tag, and status:

   ```markdown
   ## Overall Checklist

   - [ ] (R1-C2) Add assumption hierarchy table to §3.1 — commitment: `approved_for_rebuttal` — status: pending
   - [ ] (R2-C1) Clarify novelty delta vs. Smith'24 in §2 related work — commitment: `already_done` — status: verify wording
   - [ ] (R3-C4) Add runtime breakdown figure to Appendix B — commitment: `future_work_only` — status: deferred, note in camera-ready
   ```

3. **Commitment summary** — counts of `already_done` / `approved_for_rebuttal` / `future_work_only`, plus any blocking `needs_user_input` items.

4. **Out-of-scope log** — reviewer concerns that will **not** trigger a paper revision (e.g. `deferred_intentionally`, a point answered by argument with no edit), with a one-line reason each. This keeps the checklist honest: nothing silently disappears.

5. **Unraised errors (internal)** — errors and inconsistencies in the paper that no reviewer raised, including those found while making the promised edits: location, what is wrong, evidence pointer, one line each. The revised PDF does not fix them and no response file mentions them ("Never expose a weakness"); the user decides whether they go into the camera-ready.

Rules for `REVISION_PLAN.md`:
- Every checklist item must map to at least one `issue_id` from `ISSUE_BOARD.md`.
- Every promise in the canonical draft(s) that implies a paper edit must appear as a checklist item — if it is not in the plan, it is a commitment-gate violation.
- Never add items that are not backed by the draft, by user-confirmed evidence, or by a user-approved edit deliberately kept out of the response text (mark these `unpromised` — e.g. Limitations defenses).
- On rerun / follow-up rounds, update checkbox state in place rather than regenerating from scratch.
- Before any edit to the paper for a revised PDF, read [revised-pdf.md](revised-pdf.md).
