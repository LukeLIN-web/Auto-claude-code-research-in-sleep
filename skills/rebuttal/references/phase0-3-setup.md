# Phases 0–3: inputs, raw reviews, issue board, strategy

Read at the start of a first run, and when a new batch of reviews arrives. The step numbers are fixed: other files cite them as "Phase 3 step 6" and the like. File roles: [artifacts.md](artifacts.md).

## Required Inputs

1. **Paper source** — PDF, LaTeX directory, or narrative summary
2. **Raw reviews** — pasted text, markdown, or PDF with reviewer IDs
3. **Venue rules** — venue name, character/word limit, text-only or revised PDF allowed, rendering mode (one shared response or independent reviewer threads)
4. **Current stage** — initial rebuttal or follow-up round

If the venue or its character/word limit is missing, **stop and ask** before drafting. The rendering mode defaults to `per_reviewer_thread` (`SKILL.md` Constants); ask about it only when the venue is not ICLR on OpenReview and its interface is unclear.

## Phase 0: Resume or Initialize

1. If `rebuttal/REBUTTAL_STATE.md` exists → resume from recorded phase
2. Otherwise → create `rebuttal/`, initialize the canonical documents for the active `VENUE_MODE` ([artifacts.md](artifacts.md)) — never the other mode's files
3. Load paper, reviews, venue rules, any user-confirmed evidence

## Phase 1: Validate Inputs and Normalize Reviews

1. Validate venue rules are explicit
2. Normalize all reviewer text into `rebuttal/REVIEWS_RAW.md` (verbatim)
3. Record metadata in `rebuttal/REBUTTAL_STATE.md`
4. If ambiguous, pause and ask

## Phase 2: Atomize and Classify Reviewer Concerns

Create `rebuttal/ISSUE_BOARD.md`.

For each atomic concern:
- `issue_id` (e.g., R1-C2)
- `reviewer`, `round`, `raw_anchor` (short quote)
- `asked_for`: what the raw text literally requests, and nothing more. Name the object (which baselines, which experiment, which analysis) and add a metric or granularity only if the reviewer named one. "Compare with X and Y" → `asked_for: comparison with X, Y; metric not specified`. This field decides what "explicitly asked" covers under "Never expose a weakness" ([phase4-drafting.md](phase4-drafting.md)).
- `issue_type`: assumptions / theorem_rigor / novelty / empirical_support / baseline_comparison / complexity / practical_significance / clarity / reproducibility / other
- `severity`: critical / major / minor
- `reviewer_stance`: positive / swing / negative / unknown / bad_faith_suspected
  - `bad_faith_suspected` — the review contains verifiable false claims about the paper, hallucinated references, content-free or LLM-generated text, hostile language, or pressure. A merely strict reviewer is `negative`, not this. Triage and reporting: [misconduct-reporting.md](misconduct-reporting.md). Every card still gets a public answer.
- `reviewer_priority`: standard / pivotal
  - `pivotal` — a reviewer whose response is likely to affect the decision if addressed well: low or borderline rating, addressable concerns, and enough confidence/influence to matter. Phase 3 allocates extra drafting and stress-test budget here.
- `response_mode`: direct_clarification / grounded_evidence / nearest_work_delta / assumption_hierarchy / structural_distinction
  - `structural_distinction` — for "your method reduces to X / is just generic Y / is subsumed by Z" attacks. Pattern: do not agree to the reduction; state the structural feature your parameterization preserves that X/Y/Z does not capture, backed by a concrete mechanism (theorem dependency, derivation step, or empirical consequence). Never use rhetorically without the supporting mechanism.
- `status`: open / answered / deferred_intentionally / needs_user_input

## Phase 3: Build Strategy Plan

Create `rebuttal/STRATEGY_PLAN.md`.

1. Identify 2-4 **global themes** resolving shared concerns
2. Choose **response mode** per issue
3. Build **character budget** (10-15% opener, 75-80% per-reviewer, 5-10% closing) — applies in `single_document` mode; in `per_reviewer_thread` mode, set per-thread word/char targets instead
4. **Identify pivotal reviewer(s)** — reviewers whose vote or confidence shift would most affect the decision, especially when concerns are addressable rather than ideological. Mark them `reviewer_priority: pivotal` in `ISSUE_BOARD.md`. There may be more than one. Allocate disproportionate drafting + stress-test budget here.
5. **Story: argue what we can win** (user 2026-11-07: 「都是故事上 强调novelty，强调和过去工作的提升，可以吵赢的」). The narrative of every reply leans on the paper's novelty and its improvement over prior work — the arguments we can win. Write each global theme as one of these; pair with "Never expose a weakness" (Phase 4, [phase4-drafting.md](phase4-drafting.md)).
6. **Check instance-level complaints by hand** (「单个样本之类的需要手动check下具体咋回事」). When a concern cites a specific sample, example, input or table cell, open that exact instance and see what actually happened before choosing a response mode; do not answer it from aggregate statistics or from the reviewer's description. Record the finding in the issue card. The same holds for implementation questions ("which parameters are trained", "how is X computed", "what does the checkpoint contain"): answer from the training script, the framework source for any flag whose meaning matters, and the released artifact — never from the paper's own wording, which is what the reviewer is questioning ([rhetoric.md](rhetoric.md) C14).
7. **Pick the lever per reviewer** (「他给1分不太对，但是不是扳不回来 2分哥，看起来是只要补实验就可以 1分哥，主要是要和他掰扯到毛病挑不出来」). A low score is not final. For each negative-score reviewer, write in `STRATEGY_PLAN.md` which lever moves them:
   - `experiments` — the concerns are missing evidence (e.g. a typical 2): run what they asked for; the reply mostly reports it.
   - `argument` — the concerns attack soundness or claims (e.g. a typical 1): go through every objection and close it — refuted with evidence already in the paper or in user-confirmed new results, or closed with an approved fix — until nothing is left to fault. No point goes unanswered.
8. **Posting order** (「先一个一个回复，看正分审稿人愿不愿意confirm，他们一般confirm之后就不动了. 然后麻烦的负分先留到最后」). Post replies one reviewer at a time, positive-score reviewers first: once they confirm their score they rarely move again. The difficult negative-score reviewers go last. Record the order in `STRATEGY_PLAN.md`; drafting may run in parallel, posting follows the order (Phase 7, [posting-and-endgame.md](posting-and-endgame.md) § 1). **Every board, doc and HTML view lists the reviewers in this same order from its first version: highest score first, lowest last** (user 2026-11-12「下次应该把高分的放前面, 你先让正分confirm」). Do not lead with the lowest-scoring or most confident reviewer.
9. Identify **blocked claims** (ungrounded or unapproved)
10. If unresolved blockers or evidence gaps (a concern that needs a new experiment) → pause and present them to the user
