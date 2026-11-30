---
name: rebuttal
description: "Workflow 4: Submission rebuttal pipeline. Parses external reviews, enforces coverage and grounding, drafts a safe text-only rebuttal under venue limits, and manages follow-up rounds. Use when user says \"rebuttal\", \"reply to reviewers\", \"ICML rebuttal\", \"OpenReview response\", or wants to answer external reviews safely."
argument-hint: "[paper-path-or-review-bundle]"
allowed-tools: Bash(*), Read, Grep, Glob, Write, Edit, Skill, mcp__antigravity__antigravity, mcp__antigravity__antigravity-reply, mcp__grok__grok, mcp__grok__grok-reply, mcp__claude-review__review, mcp__claude-review__review_reply, mcp__claude-review__review_start, mcp__claude-review__review_reply_start, mcp__claude-review__review_status
---

# Workflow 4: Rebuttal

Prepare and maintain a grounded, venue-compliant rebuttal for: **$ARGUMENTS**

## Scope

Text-only replies under a character limit, one self-contained reply per reviewer thread, and the follow-up rounds after them. The skill does not run experiments, upload a revised PDF or post anything: every reply, nudge and AC note is a draft the user posts.

## Constants

- **VENUE = `ICLR`** — Default venue: the platform rules in the references (comment titles and readers, character limits, AC notes, the misconduct channel) are ICLR's on OpenReview. For another venue, re-read its rules before using any of them.
- **VENUE_MODE = `per_reviewer_thread`** — each reviewer thread renders independently (ICLR on OpenReview); `single_document` for one shared author response. Confirm the venue/interface before drafting if unclear.
- **REBUTTAL_DIR = `rebuttal/`**
- **REVIEWER_BACKEND = `codex`** — Default: Codex xhigh stress tester. Use `--reviewer: oracle-pro` only when explicitly requested; if Oracle is unavailable, warn and fall back to Codex xhigh. See `../shared-references/reviewer-routing.md`. The call itself is in [references/stress-test.md](references/stress-test.md).

> Override: `/rebuttal "paper/" — venue: NeurIPS, character limit: 5000`

## Safety Model

Three hard gates — if any fails, do NOT finalize:

1. **Provenance gate** — every factual statement maps to: `paper`, `review`, `user_confirmed_result`, `user_confirmed_derivation`, or `future_work`. No source = blocked.
2. **Commitment gate** — every promise maps to: `already_done`, `approved_for_rebuttal`, or `future_work_only`. Not approved = blocked.
3. **Coverage gate** — every reviewer concern ends in: `answered`, `deferred_intentionally`, or `needs_user_input`. No issue disappears.

## Rules that hold in every phase

- **Never concede** (user 2026-11-07: 「不能有任何让步」). No sentence in a response file, and no edit in a revised PDF, agrees that a criticism of our work is right, retracts or narrows one of our claims, adopts the reviewer's deflating term for it, credits our design to prior work, or admits a limitation, an error or an unfinished part. Exceptions and wording: [references/phase4-drafting.md](references/phase4-drafting.md).
- **Never expose a weakness** (user 2026-11-07: 「所有暴露缺点的都不提. 如果 reviewer 明确要了, 那给 user 定」). Nothing in a response file reveals a weakness of our work unless the reviewer explicitly asked for that exact thing. If the reviewer did ask, mark the issue `needs_user_input` and write it only the way the user rules. What counts as a weakness, and what "explicitly asked" covers: same file.
- **Write for the AC.** The reviewer may never move; the AC must see each point met with evidence. Outlier framing goes only into the AC-only closing note (posting-and-endgame § 2b).
- **One authored copy.** Response text lives in one canonical file per reviewer or per posted comment; every other view is regenerated from it, and no character count is written into any document ([references/artifacts.md](references/artifacts.md)).
- **Rulings reach every draft.** When the user rules on an open question, record the ruling in `ISSUE_BOARD.md` (with the draft wording) and `REBUTTAL_STATE.md` right away. Then check every response file already written against it, including files another session drafted, and update them.
- **Anti-hallucination citations.** Any reference added must go through DBLP → CrossRef → [VERIFY].

## Workflow

If `rebuttal/REBUTTAL_STATE.md` exists, resume from the phase it records; otherwise start at Phase 0. At the start of a phase, read its file in `references/`; never work from memory.

| Phase | When | Read at its start |
|---|---|---|
| 0–3 Set up: inputs, raw reviews, issue board, strategy | first run, or a new batch of reviews | [phase0-3-setup.md](references/phase0-3-setup.md), [artifacts.md](references/artifacts.md) |
| 4 Draft | writing or rewriting any answer of a round-1 reply | [phase4-drafting.md](references/phase4-drafting.md), [rhetoric.md](references/rhetoric.md), [comparison-rules.md](references/comparison-rules.md) |
| 5 Lints | after any change to a response file | [lints.md](references/lints.md) |
| 6 Stress test | before round 1 is handed to the user; after that, only a round-2 reply that carries a new analysis (round2-replies § 5) | [stress-test.md](references/stress-test.md) |
| 6.5 Wording pass | once, on the finished round-1 draft (user 2026-11-09: 「rebuttal 生成完了, 用这些方法过一遍措辞」) | [wording-pass.md](references/wording-pass.md); the blind reader gets only [blind-read.md](references/blind-read.md) |
| 7 Finalize, posting order, closing note | round 1 ready to post; last 24 h of the discussion | [posting-and-endgame.md](references/posting-and-endgame.md) |
| 8 Follow-up: reviewer comments, nudges, score requests, all-reviewer thank-you | anything after round 1 is posted | [round2-replies.md](references/round2-replies.md): § 1–§ 2 first, then the section for the task (§ 3–§ 8; nudges are § 6a–6c), and § 5 when the reply carries a new analysis. Reread that section before writing each reply |

Read only when its case comes up:

| Case | Read |
|---|---|
| creating a response-bearing file, or recording a posted comment | [artifacts.md](references/artifacts.md) |
| a co-author touched the shared draft; creating or syncing the collaborator doc | [collaboration.md](references/collaboration.md) |
| any edit to the paper for a revised PDF | [revised-pdf.md](references/revised-pdf.md) |
| `reviewer_stance: bad_faith_suspected`, the user asks to report a reviewer, or a negative-score reviewer stays silent after its nudge | [misconduct-reporting.md](references/misconduct-reporting.md) |

## Review Tracing

After each `spawn_agent` or `send_input` reviewer call, save the trace following `../shared-references/review-tracing.md`. Write files directly to `.aris/traces/rebuttal/<date>_run<NN>/`. Respect the `--- trace:` parameter when present (default: `full`).
