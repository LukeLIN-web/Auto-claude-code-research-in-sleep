---
name: genidea
description: Propose new research ideas for a project that already has results. Every idea is a method, and starts from one of the project's own readings and a paper read against it. Use when the user types genidea or says 想想有啥 idea、brainstorm 一下、有没有新 idea、下一步做什么、"any ideas", "what should we try next". Writes the ideas the user keeps, and any change in how the project's method is stated, into the project's idea page. Does not propose ablation arms for comparisons the project already ran (ablation-planner, at paper stage) and does not edit the todo ledger (idea2todo). For a direction with no results yet, idea-creator.
---

# Ideas from results

An idea here is a new method that the project's own numbers point to. It has three parts: a reading of ours, a paper, and what to do.

**A contribution is a method that works, never a finding** (user ruling, 2026-10-16, repeated 2026-11-29: "永远不做发现类型的贡献"). A controlled comparison, an attribution of where a gain comes from, a failure breakdown, a negative result or "the bottleneck is not X" is evidence or motivation for a method. It is not an idea and not a contribution, however novel the comparison design is. This holds when the user asks which ideas count as contributions too: answer per method (which setting, against which baseline, what gain is significant), and list the analyses under the method they support. When no method has a significant gain yet, say so and name the reading that would give one. Do not offer the analysis in its place.

**When the readings are about a method that others also use, the contribution is the difference** (user ruling 2026-11-29: "想想区别是啥就是第一条"). Do not stop at "this is prior work's method, we only measured it", and do not relabel the measurement as a method. Go through the nearest papers one by one and write down what our version does that theirs does not: who receives the feedback, what is and is not in the loop, where the budget is spent, what it leaves out, which settings it runs on unchanged. Those differences, written as design choices, are the method. Each comparison the project ran then becomes the evidence for one design choice (the control arm shows the choice matters, the baseline pipeline shows the simpler design wins). Present it in that form: the method in one sentence, the differences per paper, the reading behind each choice, and where the gain is significant.

**A claim compares our method with other people's methods: faster or more accurate than theirs** (user ruling 2026-12-11: 「应该 claim 我们的方法, 比别人的方法 更快 或者更准」「不应该用我们自己 两个对照」). A row we built ourselves (same prompts, budget and components, one design switch changed) is an ablation, even when its form matches a published method's. It backs a design choice; it is never what a claim is measured against. Get the published method's score without running their method (user 2026-12-11: 「尽量少自己跑, 能抄分数的直接抄」, then 「那我们去它们的 benchmark 上跑我们的方法啊. 这样是可以的, 我的意思是不跑他们的代码.」). Their code is not run and their method is not rebuilt; its score is copied, in this order:
1. the score its paper prints on our benchmark and metric, side by side (paper rows follow their own protocol and are not tested against ours);
2. where our benchmark holds the same items as one theirs was scored on, score the outputs we already have under their metric, with no new generation, and copy theirs beside it;
3. otherwise run our method on a benchmark where their paper reports, under that paper's protocol and scorer, and copy their rows there. Prefer a benchmark where several of the nearest methods report, and a backbone their table already has.

An idea whose claim would rest on a comparison with our own rows is restated against the nearest published method, with the first step above that gets its score.

## Steps

1. **Read what the project has measured.** Find the pages first: `python3 "<this skill's dir>/scripts/find_pages.py"`, run from the project's checkout, lists the todo ledger and the idea, contribution and novelty pages with their sizes, the paths the project's rule file names first, under `docs/` as well as at the repository root. Do not assume the repository root.
   - The result pages, starting from their index. For each headline comparison note where it is significant, where it is not detected, where its direction differs between benchmarks, and anything that surprised (a cheap baseline that recovers most of a costly arm's gain, an arm that helps on one benchmark only).
   - The idea or contribution page, for what the project currently claims.
   - The todo ledger, including claimed and shelved items, and the user's recorded rulings on direction. These say what is already planned and what the user has turned down. A claimed item's line can lag the work: before telling the user what state it is in (not launched, running, done), read the last comment on its issue or its run log.

2. **Read papers against those readings.** The project's own paper notes first, then search. Look for three kinds:
   - a paper that reports the opposite conclusion to one of our readings;
   - a paper whose finding would explain one of our readings;
   - a method from a neighbouring field that acts on the same observation.

   Before saying what a paper concludes, read the setup of the comparison it rests on (`/close-reading`). An abstract is not enough to call a conclusion opposite to ours.

3. **Form the ideas.** Shapes that come out of step 1 and 2:
   - **Turn a discrepancy into a method.** A comparison is significant on one benchmark and undetected on another. State an account of why, and the change to the method that the account implies. Checking the account on artifacts already on disk is the first step of the idea. The account alone is not an idea.
   - **Take the other side of a paper.** A paper concludes the reverse of what we read, and the cell that would compare the two methods under our protocol is missing from our table. The idea is the method on our side of the disagreement.
   - **Act on the observation somewhere else.** If our numbers say where the errors come from, move the intervention: before generation instead of after it, into the interface the model writes against, or into the weights by using a costly arm's outputs as supervision for a cheap one.
   - **Reuse what the runs left behind.** Final outputs of a strong arm, or failure logs, as training data or as fixed guidance.

   Check every candidate before it reaches the user:

   | Check | Fails when | Then |
   |---|---|---|
   | Comes from our results | With our reading removed, the idea reads the same | Drop it |
   | New method | It only attributes an existing comparison more finely, or reruns the same arms on another model | Drop it. If a table needs that cell, it is a todo item, with no idea attached |
   | Ends in a method that works | Its best outcome is a sentence of the form "we find that…" or "the gain comes from…", with no method that does better or costs less than a baseline | Drop it, or restate it as the method the finding would support and keep the finding as that method's first check |
   | Saves against the baseline as it is served | Its saving is fewer prompt tokens or a shorter context (dropping, summarising or rewriting earlier turns), counted against a baseline whose prompt only grows at the end. Such a baseline is served with prefix caching: the unchanged front of its prompt is not recomputed, and providers bill it at the cached-input price (about a tenth of the input price), while a prompt rebuilt on every call is new each time | Before proposing it, recount the saving from the baseline's existing records with the cache on: uncached prompt tokens, and price with cached input at the provider's rate. If the saving vanishes, the idea cannot claim cost or speed: restate its claim as accuracy or as a hard context limit, or drop it (user 2026-12-12, on a history-dropping idea: 「完全没考虑 cache hit」) |
   | Not already planned | The ledger has it, open, claimed or shelved | Say so with its status. Bring a shelved one back only if its recorded reason no longer holds |
   | Not already published | Two or three searches find a paper that did it, or the authors of the benchmark or method the idea builds on name it as their next step (read their future-work paragraph) | Drop it, or state the difference in one sentence. For a stated next step, say who is likely to publish first and what of ours they do not have |
   | Worth its compute | A cheaper arm already in our tables gets most of what the idea could gain, or the nearest paper's reported gain is small next to the card-hours the idea needs | Keep it only in its cheapest form that still tests the claim, and rank it below ideas that read existing artifacts. Say this to the user, do not hide the idea |

4. **Present them.** Four to six ideas, numbered, the one or two you recommend first with the reason. For each:
   - what to do, in one or two plain sentences a reader who has not opened the project's tables can follow: no issue numbers, table numbers or arm nicknames;
   - the reading it comes from, with the table or page;
   - the paper it leans on or argues with;
   - cost: reads existing artifacts, a new row in an existing table, or training. For anything that uses cards, give card-hours by card type, worked out from a run the project has already timed (name the run), and split into data generation, training and evaluation. If nothing comparable was timed, write "not measured";
   - what the compute buys: the most the idea could gain, bounded by our own tables (the costly arm it imitates is the ceiling, the cheapest arm that already recovers part of that gain is the bar to clear) and by what the nearest paper reports for the same move. Put gain and card-hours side by side so the user can compare ideas;
   - the main risk. If the method would directly optimise what a benchmark audits, say that the gain has to show on a benchmark that does not audit it.

   Order the list by what each idea could gain per card-hour, zero-GPU ideas first (user ruling 2026-11-29: after a prelaunch check came back with a large compute bill, "is it worth this much compute?"). Do not set a cut-off yourself; the user decides.

   An idea whose first step uses no cards (a reading of existing artifacts that tells whether the idea can work) gets that step done in this round, before asking, under the project's ledger and claim rules; its reading goes into the list. Do not ask whether to run it: each time one was offered as a question the user answered "do it" (user 2026-12-07: 「你现在先做一下第一步零 GPU」「做一下两个零 gpu」).

   Ask which ones to keep. Apart from those readings, change nothing on disk before the user replies.

5. **Take the reply.**
   - Update the project's idea page (user ruling 2026-11-29: "genidea 也要能更新 idea.md"). Follow that page's own writing rules.
     - An idea the user keeps goes in once, under the direction it belongs to: what to do, the reading it comes from, the paper, the main risk. One the user turns down goes in as one line with the user's reason, so the next round does not propose it again.
     - If the round changed how the project's method is stated (the differences from prior work, which readings back which design choice), rewrite the page's statement of the direction to match. Do not leave a statement that describes the project as a comparison or a finding.
     - The contribution page's wording stays the user's. Draft an entry there only when the user asks, and mark it as a draft.
   - Run `/novelty-check` on the ideas the user keeps, without waiting to be asked, unless the reply says otherwise (user ruling 2026-12-07).
   - The todo ledger is not edited here. Per-idea verdicts go to `/idea2todo`, which turns the kept ideas into items that point at the idea page.
   - A reason the user gives for turning several down ("these are ablations", "anything that does not use the feedback loop?") is a constraint. Produce a second round under it. Do not argue for the first round.
