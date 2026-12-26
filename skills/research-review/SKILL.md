---
name: research-review
description: Get a deep critical review of research from a selected reviewer (Codex by default, Gemini, Grok, Claude Code, or manual). Use when user says "review my research", "help me review", "get external review", asks how much evidence each contribution of a paper has (贡献有多少论据), or wants critical feedback on research ideas, papers, or experimental results.
argument-hint: "[topic-or-scope]"
allowed-tools: Bash(*), Read, Grep, Glob, Write, Edit, mcp__codex__codex, mcp__codex__codex-reply, mcp__manual_review__review, mcp__manual_review__review_reply, mcp__antigravity__antigravity, mcp__antigravity__antigravity-reply, mcp__grok__grok, mcp__grok__grok-reply, mcp__claude-review__review, mcp__claude-review__review_reply, mcp__claude-review__review_start, mcp__claude-review__review_reply_start, mcp__claude-review__review_status
---

# Research Review via External Reviewer Backend (max reasoning)

## Constants

- REVIEWER_MODEL = Codex default (whatever the host's Codex config names; not pinned — see `shared-references/reviewer-routing.md`), reasoning effort `max` (deep-audit tier; capability fallback per `reviewer-routing.md`, never below `xhigh`). An override must be an OpenAI model.
- **REVIEWER_BACKEND = `codex`** — With no `— reviewer:` argument and no project
  `.aris/reviewer.json` this is the route (`reviewer_route.py --project <root>
  --host claude-code --tier deep` prints the same), so there is nothing to
  resolve. A selected Gemini/Antigravity, Grok or Claude Code route takes its
  first and reply calls, model and effort from
  [reviewer-backends.md](../shared-references/reviewer-backends.md), manual and
  Oracle from `reviewer-routing.md`, with the same prompt files and cwd; a
  selected route that is unavailable does not fall back silently.
- **REVIEWER_PERSONA = `P3`** for a manuscript — The frame the reviewer is asked to adopt, from
  [`../shared-references/reviewer-personas.md`](../shared-references/reviewer-personas.md).
  `P3` (Referee) fills the venue's own form at the venue's acceptance bar, with
  every score out of 10 at every venue. `P1` (Gatekeeper) is told to reject by
  default, so its score says nothing about acceptance (user 2026-12-25: 「审稿提示词是默认拒稿的 也太扯了吧」):
  a manuscript gets it only on `— persona: P1`; an idea or project, which has no
  venue form, gets its proposal-stage variant. `— persona: P2` gives an
  unscored, six-heading, evidence-anchored review when the deliverable is a
  verifiable fix list rather than a rating. It sets the logic thread; a
  manuscript's structure thread always runs P4.
- **REVIEW_INPUT = `source`** — What a manuscript's reviewer may read. `source`
  (default): the LaTeX source directory and, if one is supplied, the compiled
  PDF. `pdf`: the compiled PDF and nothing else, as a conference reviewer sees
  the submission; see *PDF-only mode*. Override with `— input: pdf`; a project's
  own instructions may fix the mode, and then every call follows it.

## The reviewer reads the manuscript, never the repository

User ruling 2026-09-09: 「codex 不应该看仓库,不然太严格了」 and 「ARIS 有分开的 skill,一个看仓库、
一个不看,问题是你没有调用正确」. A real reviewer has only the PDF, so the reviewer
here gets only the manuscript; one that reads the repository judges the paper by
numbers its reader never sees (data files, result pages, configurations the
authors ruled out of the paper). "Have Codex review the paper" means this skill.
Checking the paper's numbers against the repository is `/paper-claim-audit`, the
one audit that should read it. Do not run a review through `ask-codex` with a
hand-written prompt from the repository root, do not give it a `cwd`, and do not
build a review script of your own. A report written by a reviewer that did read
the repository runs too strict: read its weaknesses with that in mind.

**Before a weakness becomes an experiment, check its premise against the code,
not the manuscript.** The reviewer reads only the manuscript, so a wrong sentence
in it gives the reviewer a wrong premise; a "confirmed" in the report's check
column proves only that the sentence is in the manuscript, not that it is true.

## Two reports for a manuscript

A manuscript gets two reviewer threads and two reports, one on logic and one on
structure (user 2026-11-16: 「一个看逻辑, 一个看结构」). Start both in Round 1,
in parallel, as fresh threads over the same brief and files; each keeps its own
threadId, rounds and trace, and neither is shown the other's output:

- **Logic thread** — REVIEWER_PERSONA: are the claims new, supported and
  consistent.
- **Structure thread** — P4 (`reviewer-personas.md` §8) + FLOAT AND ARGUMENT
  MAP: what each section is for, where content sits, how long each part runs,
  whether every float serves an argument, and which passages support none.

An idea or project context has no sections: it gets the logic thread only.

**Report each thread as it lands** (user 2026-11-16: 「先汇报出来的, 这样节约时间」).
The threads finish at different times. When one returns, spot-check its anchors,
save its trace, write its report, and give the user its findings at once. Do not
hold one thread's results until the other returns. The thread still running is
named as running, never summarized ahead of its reply. The message for the
second thread gives only its own findings.

## The contribution ledger comes first

A manuscript's logic report, and the reply that delivers it, open with how much
evidence each contribution has; the list of fixes comes after it (user
2026-12-22, handed a long list of fixes: 「我想知道是一个最重要的事情, 就是你觉得论文的贡献
论点 有多少论据」). The executor writes it once the logic thread has returned, from
the manuscript and the project's result pages, and never sends it to a reviewer
([`reviewer-independence.md`](../shared-references/reviewer-independence.md)).

Split every item of the contribution list, and every claim only the title or the
Abstract makes, into claims a single comparison could settle. One row each:

| claim, with its location | new? | evidence for | evidence against, or what limits it | verdict |
|---|---|---|---|---|

**new?** names the nearest earlier paper that already has the property, or says
none was found and where that was searched; a result row gets "result". A method
property that is not new is lowered or removed whatever its evidence, by *Claim
only what is new* in `research-paper-writing/references/contribution-list.md`
(user 2026-12-25). Never recommend an experiment to support such a claim.

**Count independent evidence, not numbers printed.**

- One sample or benchmark is one piece. Several judges, metrics or baselines read
  on the same items are still one piece.
- Give the number of separate sessions, tasks or users behind a rate, from the raw
  labels. A rate that rests mostly on one of them says so.
- A win the setup fixes in advance (the baseline has no action for the case, or
  ours alone was given a rule) is marked "by construction". It supports "better
  than that system", not the reason the paper gives for being better.
- For a claim about why the method works, only a comparison that changes that one
  thing counts. Check in the code what else changed with it.
- Always give the result against the strongest baseline, a tie included. Say how
  many comparisons lean each way and how many pass the paper's own test.
- Mark a comparison chosen, or a setting fixed, after its results were read.

**Verdict**, one of four; the wording each allows is the ladder in
`research-paper-writing/references/claim-calibration.md` §2:

- **solid**: at least two independent pieces pass the paper's test, none against;
- **solid within a scope**: the same inside a scope the row names, untested or
  worse outside it;
- **thin**: one piece, or several that lean one way and none that passes;
- **none**: no comparison isolates it, or the evidence points the other way.

Under the table, in two or three sentences each: which contribution carries the
paper, and whether any method step in it is new; which is weakest, and whether the title or the first item rests on it; and
the one piece of evidence most worth adding, with its cost and what either outcome
would change in the text. When no experiment is worth it, give the narrower
sentence instead. If this overturns a recommendation made earlier in the review,
say so.

## PDF-only mode

With REVIEW_INPUT = `pdf` the reviewer judges the paper a conference reviewer
would receive: no source, no comments left in the `.tex`, no result files, no
project notes. It applies to both threads of a manuscript and to every round.

1. **Review directory.** Compile the manuscript, then put the PDF alone in a
   new, empty directory outside the project tree. The reviewer's cwd is this
   directory, read-only. Step 2's `build_prompts.py --pdf` writes everything
   else into it: the brief, the prompt files, and for the structure thread a
   copy of `manuscript-craft.md` that it gives as `[SECTION POLICY]`.
2. **Brief.** `build_prompts.py --pdf` writes `brief.md`: the venue, the PDF,
   the submission status passed as `--status` (which pages are frozen, if
   any), and that the PDF is the whole submission and nothing outside this
   directory may be read. Do not copy an earlier round's brief. A brief
   written by hand (`--brief`) lists no source file, no figure or table
   directory, and no path into the project.
3. **Anchors.** The reviewer anchors each finding to a page, a section, a
   figure or table number as printed, and a quoted sentence; it cannot give a
   file and line. The executor maps each anchor to the source during the
   spot-check. The anchor rule and its four cases are unchanged.
4. **Checkers.** Step 1's mechanical checkers still run on the source; the
   executor runs them, and their output is never sent to the reviewer.
5. **Scope check.** When a thread returns, `save_thread.py --review-dir
   <review dir>` (see *Review Tracing*) prints every path the thread opened
   outside the review directory and exits 1 when there is one. A finding that
   rests on such a file is dropped as an anchor that does not hold (case 2);
   the report records what was read, and the script saves the trace without
   `--review-scope-complete`. A read-only sandbox does not confine reads to the
   cwd, so this check is what enforces the mode.
6. **Report.** Each report's first paragraph states that the reviewer saw only
   the PDF.

A finding that the PDF cannot settle (for example, whether two tables share a
set of episodes) arrives as `No direct evidence found in the manuscript.` and is
handled as case 3: the paper should say it, or the executor confirms from the
source that it already does and drops the finding.

## Passages that expose a weakness

Some findings are anchored on a passage in which the manuscript itself hands the
reader the weakness. Whether the reviewer flags one or the executor notices it
while spot-checking anchors, it is reported and put to the user under the rule of
`/paper-claim-audit` (*Disclosure ledger: delete what stands alone, ask about
the rest*), which owns it: the same ledger rows under their own heading in the
logic report, the stand-alone ones deleted and listed, the rest asked. A row or
cell the reviewer picked out of a table where the method is mostly higher is not
such a passage: the finding is dropped under `reviewer-personas.md` §4, case 4.

## Persona

The logic thread gets the persona template of `reviewer-personas.md` (§7 for
P3, §3 for P2, §2 for P1) exactly as written, with only its bracketed fields filled:
`scripts/build_prompts.py` (Step 2) copies it.

**Venue form (P3).** Save the venue's review form as a text file and pass it as
`--venue-form`: every field and its instructions in the venue's own words, copied
from this year's reviewer instructions on the venue's site. A form the user
pastes wins. Only when the year's form is not out yet, write the file
from the venue's row in `/peer-review` (*Venue Forms*), and say so in the report.

**Every score is out of 10**, at every venue. The script appends the ten-point
scale (`reviewer-personas.md` §7) after the form, and it replaces the scale the
form prints. A score from an earlier review on another scale is given as the
ten-point value with the same verdict word, marked as converted.

The anchor rule (`reviewer-personas.md` §4) applies to every round, including the
spot-check that drops a finding whose anchor does not hold up.

At idea/project stage the artifact is not a manuscript: send P1's
**proposal-stage variant** (§2), which anchors findings to the supplied context
files and lifts the ban on citing outside literature, since prior-work coverage
is what the review is for at that stage. Name it in the prompt: `--logic-only
--input "Variant: proposal-stage (reviewer-personas.md §2)"`.

## Context: $ARGUMENTS

## Workflow

### Step 1: Gather Research Context
Before calling the reviewer:
1. For a manuscript, give the entry `.tex` file and the directories that hold its
   figures and tables (in *PDF-only mode*, the PDF alone). Do not write down what each float shows, which argument
   it serves, or where each argument's evidence sits: the reviewer builds that
   map itself ([`review-float-map.md`](../shared-references/review-float-map.md)).
2. When the source carries co-author note macros (`\alice{...}`, `\reply{...}`), the reviewer gets a copy
   without them; the manuscript itself keeps its notes:
   ```bash
   python3 <this skill's dir>/scripts/strip_notes.py <manuscript dir> <new dir> --macros alice,reply
   ```
   Compile the copy. Page counts come from its PDF, and the steps below run on the copy.
3. For a manuscript, run the mechanical checkers of the `research-paper-writing` skill before the
   reviewer is called, and keep their output:
   ```bash
   W=<skills dir>/research-paper-writing/scripts
   python3 $W/check_draft.py --abstract <abstract .tex> <introduction .tex> <experiments .tex>   # a one-file paper: that file
   python3 $W/check_figures.py --layout two <entry .tex>     # --layout one for a one-column venue
   ```
   Their flags are counts, not judgements: do not send them to the reviewer, and do not treat one as a
   finding until the sentence or caption it points at has been read.

### Step 2: Initial Review (Round 1)
Write the brief to `RESEARCH_REVIEW_REQUEST.md` (in *PDF-only mode*, into the
review directory). It carries what the templates do not: the specific questions
and the primary artifact / raw-result paths the reviewer should inspect, and for
an idea or project the context itself. Then build the prompt files:

```bash
python3 <this skill's dir>/scripts/build_prompts.py --out <prompt dir> \
  --brief <absolute path to RESEARCH_REVIEW_REQUEST.md> --venue "<VENUE>" --venue-form <form file> \
  --input "Manuscript: <absolute path> (<what it is, e.g. the compiled PDF; the whole submission>)"
# add --persona P2 or P1 (no --venue-form), --logic-only (an idea or project)

# PDF-only mode, round 1: the brief, the policy copy and both prompts go beside the PDF
python3 <this skill's dir>/scripts/build_prompts.py --pdf <review dir>/<file>.pdf \
  --venue "<VENUE>" --venue-form <form file> --status "<which pages are frozen and which can still change>"
```

It writes `logic_prompt.txt` (REVIEWER_PERSONA) and `structure_prompt.txt` (P4,
then the FLOAT AND ARGUMENT MAP block of `review-float-map.md`). Each template is
copied unchanged from its fence in shared-references with only its bracketed
fields filled, and the script stops if one is left. Send each file, unedited, as
its thread's whole prompt, both fresh threads in the same turn. In PDF-only mode
each file's head already says that the cwd is the whole submission and nothing
outside it is read, so the pointer sentence below is sent alone:

```
mcp__codex__codex:
  config: {"model_reasoning_effort": "max"}
  sandbox: read-only
  cwd: <review cwd>
  prompt: |
    Your complete prompt is <absolute path to logic_prompt.txt>. Read it and
    follow it exactly as written.
```

The structure thread is the same call on `structure_prompt.txt`. When the
`codex` MCP server is not connected in this session, or a call ends on the
account's usage limit, run the bridge's own `codex exec` command with each file
on stdin, and `codex exec resume` for follow-up rounds:
[`references/codex-exec.md`](references/codex-exec.md). Check successful
completion and actual file coverage before interpreting a response.

### Step 3: Iterative Dialogue (Rounds 2-N)
A manuscript's logic and structure threads continue separately, each with its
own threadId. Every round follows `reviewer-personas.md` §5: re-submit the
current files and have the reviewer re-check each prior criticism against them
and rule SUSTAINED / OVERRULED / PARTIALLY SUSTAINED. Do not argue the point in
prose — an account of what you changed, or of why the criticism was wrong, is
exactly what `shared-references/reviewer-independence.md` forbids passing to a
reviewer. Write the updated brief, such as `RESEARCH_REVIEW_ROUND_2.md`, rerun
the script with `--round 2 --brief <its absolute path>` (the structure thread's
prompt carries the FLOAT AND ARGUMENT MAP block again), and send:

```text
mcp__codex__codex-reply:
  threadId: [saved reviewer threadId from Step 2]
  # replies inherit the thread's model and effort
  prompt: |
    Your complete prompt is <absolute path to logic_prompt_round2.txt>. Read it
    and follow it exactly as written.
```

### Step 4: Document Everything
Write a **logic report** and, for a manuscript, a **structure report**, each
self-contained and each written when its own thread returns (see *Two reports
for a manuscript*). When an earlier report on this manuscript exists, the
report opens with two counts: findings that are new against that report, and
edits proposed. Findings the user already ruled on are listed once, by pointer
to the earlier report, not restated. Both go in one directory per reviewed draft, beside the raw
files: the brief, the prompt files, each thread's raw reply and the checker
output. Each report opens with one paragraph: thread
id, reviewer model and effort as run, how it was called (MCP tool or `codex
exec`), what the reviewer was given, and the rating out of 10 with its verdict
(`6 of 10, Weak accept`). A P1 score is named as reject-by-default each time it
is given, never leads the reply, and is compared only with other P1 scores.
Then, each under its own heading, the logic report has:
- the contribution ledger, first (see *The contribution ledger comes first*)
- what the reviewer credits
- the major issues and, apart from them, the other suggestions: each with its anchor, whether the anchor holds, and what to do
- the findings an experiment can address: the experiment and the claim or table cell it would settle; say so when there are none
- the passages that expose a weakness, each with the question to the user (see *Passages that expose a weakness*)

and the structure report has:
- the section map and every structure issue whose anchor holds, with its move
- the float map and argument map, and every float and argument flagged
- under its own heading, every passage and every row or column of a table that supports no argument (flag 6): the quote or its name, its location, one line on what it is, and the proposal (for a row or column whose numbers favor the method, the sentence to add; otherwise delete it, or put it to the user, with the reason)
- under its own heading, every variant that extends the method (another round, more steps, more data) and is neither better nor settled (flag 7): its location, its numbers against the method's, whether a main-text sentence rests on it, and the proposal, which is to hide it (`review-float-map.md`, Acting)
- under its own heading, every printed number a reader cannot trace (flag 8): the quote, its location and its kind (a solved value, a chosen setting with no reason, an `N of M` cell, extra digits).
- the checker warnings of Step 1 that hold after reading the text they point at, under their own heading, apart from the reviewer's points

Both reports also list the findings dropped (an anchor that does not hold,
`reviewer-personas.md` §4 case 4, or a point the user has already ruled on), each
with its reason, and, when an earlier draft was reviewed, what changed against
that report. The user's rulings on a report are appended to it under their own
heading with the date; a follow-up round is appended to the same report.

**A question to the user is asked inside the finding it comes from**, in the
reply and in both reports (user 2026-12-22: 「不要单独说因为太缺乏上下文了」). The
finding says in plain words what the manuscript claims, which numbers are at
stake and, when the user ruled on that passage before, what they ruled, when and
why; look the reason up first, and say so when none is on record. Before
writing that none is, read the project's idea page and memory index through: a
keyword search misses a ruling worded in the negative ("not public" when the
search was for "release"). The options
and the recommendation follow in the same item. Neither the reply nor a report
ends with a separate list of open questions: a question that belongs to no
finding is written up as one, with the same context.

With `— composed: <canonical-report-path>` (`/idea-discovery` passes it), fold
the conclusions into that report and cite the trace path instead of writing a
report of your own; without the directive, never infer composed mode
([`output-composition.md`](../shared-references/output-composition.md)).

## Review Tracing

When a thread returns, run this once for it from the project root. It writes the
thread's reply to `<report dir>/<thread>_review.md`, prints the model, effort,
sandbox and cwd the thread ran under, and saves the trace (request, response,
meta, and the session rollout) under `.aris/traces/research-review/<date>_run<NN>/`
through `tools/save_trace.sh`, which it finds itself:

```bash
python3 <this skill's dir>/scripts/save_thread.py --thread logic --thread-id <threadId> \
  --prompt-file <logic_prompt.txt> --out <report dir> --verdict "<score, verdict>" \
  --executor-model <the model running this skill>
# structure thread: --thread structure.
# the reviewer had a directory of its own (PDF-only mode, a copy without notes): add --review-dir <that directory>.
# codex exec route: add --tool "codex exec"; a follow-up round: --round <N>.
# reviewer ran on another machine: copy its session rollout here and pass --rollout <file>.
```

Do not write the trace files by hand or copy an earlier run's `meta.json`; skip
the trace only under `--- trace: off`. The
policy behind the trace (forensic, never silently skipped) is
`shared-references/review-tracing.md`; a reviewer on another backend is saved
with `tools/save_trace.sh` directly, per `reviewer-backends.md`.
