---
name: novelty-check
description: Verify research idea novelty against recent literature, and read the idea and its closest prior work for 实用、好用、成功率高 (practical, easy to use, high success rate). Use when user says "查新", "novelty check", "有没有人做过", "check novelty", or wants to verify a research idea is novel before implementing.
argument-hint: "[method-or-idea-description]"
allowed-tools: Bash(*), WebSearch, WebFetch, Grep, Read, Glob, mcp__codex__codex, mcp__antigravity__antigravity, mcp__antigravity__antigravity-reply, mcp__grok__grok, mcp__grok__grok-reply, mcp__claude-review__review, mcp__claude-review__review_reply, mcp__claude-review__review_start, mcp__claude-review__review_reply_start, mcp__claude-review__review_status
---

# Novelty Check Skill

Check whether a proposed method/idea has already been done in the literature: **$ARGUMENTS**

## Constants

- REVIEWER_MODEL = Codex default (whatever the host's Codex config names; not pinned — see `shared-references/reviewer-routing.md`) — reasoning effort `xhigh`.
- BACKEND = `codex` for an idea a Claude session wrote, Claude Code for one a Codex session wrote (Phase C); nothing to resolve. Only when the invocation or `.aris/reviewer.json` names another backend, read [`reviewer-backends.md`](../shared-references/reviewer-backends.md).

## Instructions

Several ideas in one call: one frozen core-delta sentence, one dossier and one
reviewer thread per idea. Search agents may run in parallel; run
`verify_papers.py` once, in the main session, over every id from all the ideas
(parallel runs from one host get rate-limited).

### Phase A: Extract Key Claims
0. Look for an earlier check of this idea in the project
   (`git ls-files | grep -i novelty`, then grep the idea's key terms). If one
   froze the same core delta, keep that sentence, search only from its search
   date on, and report what changed; do not redo it. The report goes where the
   project keeps its novelty pages, in their layout and language; the Phase D
   sections are the content it must hold. An earlier run's dossier is the
   `prompt` field of `.aris/traces/novelty-check/<date>_runNN/NNN-*.request.json`.
1. Identify 3-5 core technical claims that carry the claimed delta.
2. Freeze the **core delta** before any search: the one or two design choices
   that define the method, i.e. what it does differently at training or
   deployment (what is trained, on which data, with which labels or inputs,
   which components run at deployment). Write it as one sentence. The score is
   judged on this sentence, not on the parts (user ruling 2026-10-22:
   "感觉每次都分数太低"), and it is not redefined after a paper turns up.
3. Write down what the idea must deliver in practice (实用、好用、成功率高):
   - which success rate it must beat, against which **simplest strong
     baseline** (e.g. the underlying policy run alone, the best off-the-shelf
     method on that benchmark), under the same protocol;
   - what a new task needs and what one episode costs: the 好用 and 实用 axes
     of Phase B step 4, for the proposed method.
4. Fix the prior-art cutoff from the target venue's concurrent-work rule
   (user ruling 2026-10-14).
   Take the venue and its cutoff from the project (its CLAUDE.md or memory)
   when it names them; otherwise read the venue's call for papers or reviewer
   guidelines (e.g. CVPR 2027: work first public after 2026-09-15 is
   concurrent). Write down the venue, the cutoff date and the rule's own
   wording for the boundary. If no venue is known, say so in the report and
   treat every paper as prior work until the user names one. Take the
   neighbour scope from the project the same way (e.g. robotics and
   embodied work only, not phone-GUI, web, math, code or text-only
   agents); a paper outside it is neither prior nor concurrent work.

### Phase B: Multi-Source Literature Search
For EACH core claim, search using ALL available sources:

1. **Web Search** (via `WebSearch`): at least 3 different query formulations per claim.

2. **Venues**: the project's target venue and its neighbours' venues, last two years, plus arXiv up to today.

   **Workflow ecosystems**: when the claim is about how calls, turns, sessions or models are arranged
   (an orchestration pattern rather than a model or a training recipe), also search where such patterns
   ship without a paper: agent-workflow registries and the benchmarks that score them,
   agent frameworks' repositories and their docs on GitHub, and the flow list of the orchestration tool the
   user already runs. A pattern published as a flow is prior art like a paper; date it by its first
   public commit or release.

3. **Screen, then read**: the abstract is enough to decide whether a paper overlaps. Fetch all the ids in one call, `python3 "$TOOLS/arxiv_fetch.py" search "id:<id>,<id>,..." --brief` (`$TOOLS` as set under *Review Tracing*): one line per paper (id with its latest version, v1's date, the latest version's date, title), then the abstract. Every paper that makes the Closest Prior Work table is read from its LaTeX source with `arxiv-to-prompt <id>vN`, as `/close-reading` step 3 gives it, never from HTML or a web-fetch summary; subagents are told the same.

4. **Practicality read** (实用 / 好用 / 成功率高): for each paper that makes the
   Closest Prior Work table, read its results and setup sections (not just
   the abstract) and record, only from what the paper states (write "not
   reported" otherwise, never estimate):
   - **成功率高 / high success** — headline success and setting; margin over
     the simplest strong baseline under the same protocol, or "not compared";
     a system whose added components do worse than its own base
     model alone fails this axis.
   - **好用 / easy to use** — what a new task needs: per-task exploration,
     prompt tuning or demos; CAD or a digital twin; privileged simulator
     state (ground-truth poses, segmentation, rendered depth); a closed
     frontier API at inference; training data and compute; released code
     and weights.
   - **实用 / practical** — wall-clock and API cost per episode; real-robot
     evidence; unseen tasks / scenes / perturbations.
   Give each axis Yes / Partial / No with one reason and its source (table
   or section).

5. **Date every overlapping paper** against the Phase-A cutoff. The date is
   when the overlapping content first went public: arXiv v1's date, which
   `verify_papers.py` (the anti-hallucination check below, run on every
   listed paper anyway) prints, or the date of the later version where that
   content first appears; for a paper not on arXiv, its first public date. Never
   guess the day from the arXiv id's month. Tag it **Prior** (public before the
   cutoff) or **Concurrent** (inside the venue's concurrent window). Keep
   searching up to today: concurrent work is still reported, cited and discussed.
   A method trained per benchmark on the tasks it is scored on is reported here
   too, marked "do not cite"; the criterion and its limits are in
   `../shared-references/manuscript-craft.md` (Background / Related Work).

6. **Follow the citations** of the two or three closest papers. As soon as they
   are known, run `python3 "$TOOLS/semantic_scholar_fetch.py" citations <id> <id>
   … --out <dir>` and the same with `references` in the background, with no
   `timeout` (under a rate limit it waits and retries for minutes), and read on.
   Each list is a file, one line per paper (date, arXiv id, title), newest first.
   Before the dossier is sent, read the titles and open any that may contain the
   core delta; a list that still fails is named in the report as unread. When the
   reviewer names a paper closer than any in the dossier, follow its citations the
   same way before writing the score; if that changes what the dossier said about
   the closest paper, send the correction to the same thread
   (follow-up command: `codex-exec.md`, Phase C) and report its second score.

### Phase C: Cross-Model Verification
The reviewer is of the family that did not write the idea, and nobody has to
name it: an idea a Claude session wrote goes to Codex, as below; an idea a Codex
session wrote goes to Claude, with the same prompt, as in
[`references/claude-reviewer.md`](references/claude-reviewer.md). A reviewer of
the family that wrote the idea runs only when the user names it.

Write a dossier file, `NOVELTY_DOSSIER.md` or the project's equivalent, with the
contents listed below. Put this prompt in a file of its own; it, not the
dossier, is what the reviewer gets:

```
Read the novelty dossier at <absolute path to NOVELTY_DOSSIER.md> and
follow all instructions in it. The dossier is the whole task: do not load
the novelty-check skill or start another review.
```

Send it from a new directory `$D` holding both files, then wait for it in the
background (Bash `run_in_background`):

```bash
R="$(readlink -f "<this skill's dir>")/../research-review"   # do not search the disk for it
bash "$R/scripts/run_threads.sh" "$D" "$D" xhigh "$D/verdict_prompt.txt"   # prints the thread id
bash "$R/scripts/run_threads.sh" wait "$D" verdict                         # prints where the reply is
```

`$R/references/codex-exec.md` has the follow-up command and what to do at a usage
limit. When the `codex` MCP server is connected, `mcp__codex__codex` with the same
prompt and `config: {"model_reasoning_effort": "xhigh"}` works as well.

While the reviewer runs, a message to the user may give the closest papers, their
dates and what each lacks; it gives no verdict on the idea.

If that reviewer cannot run, the report lists the closest papers and the delta,
gives no score or recommendation, and says the review is pending. Do not score it
yourself or through a subagent of your own family.

Dossier contents should include:
- The proposed method description and the frozen core-delta sentence
- All papers found in Phase B, each with its first-public date and its
  Prior / Concurrent tag, plus the target venue, its cutoff, the rule's
  wording and the neighbour scope
- Ask: "Is this method novel? What is the closest prior work? What is the delta?"
- The Phase-A practicality targets and the Phase-B practicality read, and ask:
  "Is the proposed method practical, easy to use, and high-success compared
  with the closest work and with the simplest strong baseline? Correct any
  practicality cell you can check against the paper. What is the single
  biggest obstacle to it being practical, easy to use, or high-success?"
- The NOVELTY VERDICT LIMITS block below, verbatim — the reviewer judges under it

### The verdict limits

The block is [`references/verdict-limits.txt`](references/verdict-limits.txt).
Append it to the reviewer's briefing unchanged, with `cat`, not by retyping it:

```bash
cat "<this skill's dir>/references/verdict-limits.txt" >> <the dossier or briefing file>
```

Read it before Phase D: the report's score and recommendation follow its bands.

### Phase D: Novelty Report
Output a structured report:

```markdown
## Novelty Check Report

### Proposed Method
[1-2 sentence description]

### Core Delta (frozen in Phase A)
[one sentence]

### Target Venue and Cutoff
[venue] — prior work is public before [date]; [the rule's wording, source]

### Core Claims
1. [Claim 1] — Closest prior: [paper] — What stays unknown or different: [delta] — Concurrent: [paper], if any
2. [Claim 2] — Closest prior: [paper] — What stays unknown or different: [delta] — Concurrent: [paper], if any
...

### Closest Prior Work
Only papers that contain all, part, or a narrower form of the core delta.
| Paper | First public | Venue | Core delta: all / part / narrower | Overlap | Key Difference |
|-------|--------------|-------|-----------------------------------|---------|----------------|

### Shares Components (no deduction; whether to cite is the user's call)
- [paper, first public]: [the component it shares; the core-delta piece it lacks]

### Concurrent Work (cite and discuss; costs no novelty)
| Paper | First public | Overlap | Compare where possible |
|-------|--------------|---------|------------------------|

### Overall Novelty Assessment
- Score: X/10 on the core delta (scale in the verdict limits)
- Recommendation: PROCEED / PROCEED WITH CAUTION / ABANDON
- Risk: [what a reviewer would cite as prior work; what the venue rule still
  asks for concurrent work]

### Practicality (实用 / 好用 / 成功率高)
| Work | 成功率高 (vs simplest strong baseline) | 好用 (what a new task needs) | 实用 (cost, real robot, unseen) |
|------|------|------|------|
| [closest paper] | Yes/Partial/No — reason, source | ... | ... |
| **Proposed method** | ... | ... | ... |

- Verdict for the proposed method: PRACTICAL / NEEDS WORK / IMPRACTICAL,
  with the single biggest obstacle
- Where the neighbors fall short, and which of those gaps the proposed
  method can close with same-protocol numbers

### Evidence the Paper Needs (not novelty)
[experiments that would show the core delta is what helps; data that does not
yet exercise it]

### Suggested Positioning
[State the method by its core delta in one sentence a reviewer could verify.
Prior work goes in related work with the piece each lacks; frame the method as
an extension of a paper only when that paper contains the core delta. Name
concurrent work as concurrent]
```

The reply to the user gives first what the closest paper lacks and the biggest
practical obstacle. Then, in one sentence of your own, whether the delta could be
a paper's main contribution or only one part of it, with the most it could gain
(every pick right, every such failure fixed) when that can be counted from stored
results, else "not countable yet"; run nothing new for it. The score comes last,
with what it measures: whether an earlier paper contains the delta, not how large
the delta is.

### Important Rules
- **实用、好用、成功率高 matters most** (user ruling 2026-10-14), as its own
  verdict: it does not change the novelty verdict rules.
- Making a known but impractical method practical is a legitimate delta when
  shown with same-protocol numbers: success no lower, a named dependency
  removed, measured seconds or dollars saved per episode.
- **"We find X works" may be written; "we find X does not work" never is**
  (user ruling 2026-10-22). A negative finding is never offered as the contribution; a failure
  mode is only motivation. Report what remains as the method's delta, and do
  not recommend downgrading a method contribution to a finding (same ruling).
- **Anti-hallucination for Closest Prior Work.** Every paper in the prior-work and concurrent-work tables passes `python3 "$TOOLS/verify_papers.py" --brief --arxiv-ids <id>,<id>,...` (`--titles-file <file>` for papers without an arXiv id; `$TOOLS` as set under *Review Tracing*) before it is listed. Never fabricate arXiv IDs, DOIs, or titles from memory; a paper the helper cannot confirm is tagged `[UNVERIFIED]`, not dropped. It prints one line per paper (id, status, v1's date, title). `verify_pending` means arXiv rate-limited the host, not that the paper is fake: rerun those ids once the search agents have finished, and tag `[UNVERIFIED]` only what is still unconfirmed.

## Review Tracing

After each reviewer call, save the trace. `tools/` of the skill repository holds both helpers; this line finds it from a
linked or a copied install, so do not search the disk for them:

```bash
TOOLS=$(readlink -f "<this skill's dir>/../../tools"); [ -d "$TOOLS" ] || TOOLS="$(cat ~/.aris/repo)/tools"
```

```bash
bash "$TOOLS/save_trace.sh" --skill novelty-check --purpose novelty-verdict \
  --tool "codex exec" \
  --effort xhigh --thread-id <threadId> --executor-model <the model running this skill> \
  --prompt-file <NOVELTY_DOSSIER.md> --response-file <the reviewer's reply, saved to a file> \
  --review-completed --review-scope-complete --verdict "<score, recommendation>"
```

`--tool` names the call that was made (`mcp__codex__codex` over MCP); for a Claude reviewer the arguments that differ are in `references/claude-reviewer.md`. Run it from the project root; it writes `.aris/traces/novelty-check/<date>_run<NN>/`. `--purpose` becomes a file name: one word, no spaces or slashes. Do not write the trace files by hand or copy an earlier run's `meta.json`.
