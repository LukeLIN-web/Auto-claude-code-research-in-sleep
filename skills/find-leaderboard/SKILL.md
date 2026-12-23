---
name: find-leaderboard
description: "Find public leaderboards a project can put its own method on, and check from the primary source that outsiders can submit. Use when the user says 有啥公开榜单可以刷、刷榜、能上哪个榜、有没有 leaderboard、怎么提交上榜, \"which leaderboards can we submit to\", \"is there an open leaderboard for X\". Reports the boards sorted by submission route, with where our base model already sits; submits nothing. Not for choosing the paper's benchmarks (shared-references/benchmarks.md) or checking novelty (novelty-check)."
argument-hint: "[task or field, e.g. text-to-CAD] [optional: a board the user likes]"
allowed-tools: Bash(*), Read, Grep, Glob, WebSearch, WebFetch
---

# Find a leaderboard to submit to

A board counts only if a system built by someone outside the maintainers can get a row on it. Many boards are run by a vendor that picks the models itself, and most benchmark papers have a results table and no intake at all.

## Steps

1. **Write down what the project can hand in**: the output artifact (video, STEP file, code, answers), the base model, and whether the contribution is a model or a system around a model. A board that accepts only model names cannot rank a harness. If the user named a board they like, open it and note its route (self-serve upload, results sent in and re-scored, hosted run); that is the kind to look for.

2. **Collect candidates** from all of these, since each misses boards the others have:
   - the project's own benchmark notes. Grep for the local words for leaderboard, submit, held-out. A note may be older than the board: a closed version, a new intake. Grep the todo ledger for the same benchmarks too: one the user already shelved is reported with that ruling and its reason, not recommended as new;
   - web search, one query per task type the project covers, with "leaderboard" and "submit" in it;
   - Hugging Face Spaces: `https://huggingface.co/api/spaces?filter=leaderboard&search=<keyword>&full=true`, one keyword per call. Tags such as `submission:automatic` and `test:private` state the route, but few Spaces carry them, so a missing tag means nothing;
   - neighbouring tasks the method already runs on, not only the project's headline task.

3. **Check the route at its primary source**: the README, CONTRIBUTING or submission page of the benchmark's own repository, or the Space's source files. A search engine's summary mixes up boards and is never the source for a route. For each candidate record:
   - how a row gets on: upload, pull request or issue, email, or none;
   - which version takes submissions now. Older versions are often closed while their pages stay up;
   - what is handed in (artifacts, raw outputs, a full run on their harness) and who scores it;
   - whether a custom harness and an open-weight or fine-tuned model are allowed. "Not stated" is an answer; write it;
   - whether the ground truth is held out, and terms that bind the project (evaluation only, no training on the cases);
   - proof that intake works: a row or a merged submission from someone who is not a maintainer, with its date.

4. **Read the rows, from data rather than from the page.** Leaderboard pages often render by script and come back empty; the rows usually sit in a results file in the repository or a submissions dataset. From it take the number of scored rows, the top, the maintainers' baselines, and every row on our base model or its size class. Those last rows say where we would land. Quote our own score beside a board only when it was produced by that board's scorer on that board's items; otherwise say it was not measured.

5. **Look for what makes a rank worth little**:
   - many submissions against one small fixed test set, or names that show tuning on the returned scores (per-item stitching, "best of" merges, partial runs);
   - top rows tied or at the ceiling;
   - tiers: an unreviewed row and a validated one are not the same claim. Say which one we would get and how to be promoted;
   - human-vote boards marked preliminary, or whose entries only the operator adds.

6. **Report.** Lead with the one to do first and why. Then one table, sorted by route: can submit ourselves, by pull request or email, cannot submit. Columns: board, what it tests, route, our position or the nearest rows to it, main catch. Give the date the rows were read and link each route's source. Boards that cannot be submitted to get one line together, so nobody looks them up again.
   - Say what a first submission takes: number of items, what has to be adapted, and cost taken from a run the project has timed, or "not measured".
   - If the project keeps benchmark notes, offer to add the boards found there.

## Before anything is submitted

Submitting publishes a row, usually permanently and under a name. It needs the user's explicit go-ahead for that board, with the submitter name and system name as they will appear. If a paper on the method is or will be under double-blind review, raise that first: check whether the board takes an anonymous name and whether the row or its link points back to the authors. Fix the configuration on public or development items, then submit the full set once; do not tune on the scores the board returns.
