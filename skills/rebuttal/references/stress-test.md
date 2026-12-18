# Phase 6: external reviewer stress test

Read at Phase 6, before round 1 is handed to the user, for a round-2 reply that carries a new analysis, and before any other reviewer call.

> **Before each reviewer slot**, follow [Selectable Reviewers](../../shared-references/reviewer-backends.md):
> resolve invocation → `.aris/reviewer.json` → Claude Code default (Codex MCP)
> with `reviewer_route.py` through the canonical helper resolver, preserving this
> slot's tier, fresh contexts, source/image inputs and deterministic gates.
> Codex examples/pins below apply only to `backend=codex`; other routes use their
> own first-call/reply contract. Save the route and actual returned identity;
> unavailable selections are `REVIEW_UNAVAILABLE`. Classify acceptance from actual
> families/completion/scope. Forward invocation reviewer/model/effort overrides
> to reviewer-bearing children. Generation workers are unchanged.

## Constants

- **REVIEWER_MODEL = Codex default** (whatever the host's Codex config names; not pinned — see `shared-references/reviewer-routing.md`) — Default model for the Codex backend. Used for internal stress-testing.
- **REVIEWER_BACKEND = `codex`** — Default: Codex MCP (xhigh). Override with `— reviewer: oracle-pro` for Oracle MCP; other backends, including manual review, per `shared-references/reviewer-routing.md`.
- **STRESS_TEST_ROUNDS_BASE = 1** — One external reviewer critique round on the full response set. Add one focused round for `reviewer_priority: pivotal` responses. Hard cap at 2 ("Iterations" below).

## Reviewer Calling Convention

For `codex`, use `mcp__codex__codex` for new review threads and `mcp__codex__codex-reply` for follow-up rounds (reuse threadId). Other backends: the note at the top of this file.

## Stress test

Use the selected backend. *For codex:*

> Resolve this reviewer slot first; the following is the `backend=codex` example.

```
mcp__codex__codex:
  config: {"model_reasoning_effort": "xhigh"}
  prompt: |
    Stress-test this rebuttal draft:
    [raw reviews + issue board + draft + venue rules]

    1. Unanswered or weakly answered concerns?
    2. Unsupported factual statements?
    3. Risky or unapproved promises?
    4. Tone problems?
    5. Paragraph most likely to backfire with meta-reviewer?
    6. Minimal grounded fixes only. Do NOT invent evidence.

    Verdict: safe to submit / needs revision
```

*For the Codex CLI:* one background session per reviewer file, so `per_reviewer_thread` files are tested in parallel. Each session is a one-shot review: its request carries the scope and, in round 2, the round-1 fixes.

```
codex exec -c model_reasoning_effort=xhigh -s read-only -C <repo root> --skip-git-repo-check \
  -o <trace dir>/<NNN>-<ID>.response.md - < <trace dir>/<NNN>-<ID>.request.md > <trace dir>/<NNN>-<ID>.log 2>&1 &
```

The prompt goes on stdin (`-`): with the prompt as an argument and stdin left open, `codex exec` stops at "Reading additional input from stdin" until it is killed. `<trace dir>` is the Review Tracing run directory (`.aris/traces/rebuttal/<date>_run<NN>/`), so the request, response and log files are the trace.

**Iterations.** Run the base round on the full draft. Then run one focused round on the `reviewer_priority: pivotal` responses, skipped when the base round raised no substantive issue in them. Hard cap at 2 rounds total (user ruling 2026-11-14: at most two review rounds per change, in every repository): tell the second round it is the last, limit it to the first round's fixes, and have it give each must-fix item as a replacement sentence; apply those and stop. Save each round to `rebuttal/MCP_STRESS_TEST_round<N>.md`; the highest round number represents the final state. If a hard safety blocker remains after round 2, report it to the user instead of running a third round.

## Review Tracing

After each reviewer call, save the trace following `shared-references/review-tracing.md` (Policy C — forensic; never silently skip). Use `save_trace.sh` (resolved per the chain in `shared-references/integration-contract.md` §2) or write files directly to `.aris/traces/<skill>/<date>_run<NN>/`. Respect the `--- trace:` parameter (default: `full`).
