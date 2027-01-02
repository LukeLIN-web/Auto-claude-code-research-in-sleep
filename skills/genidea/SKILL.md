---
name: genidea
description: Propose new research ideas for a project that already has results. Use when the user types genidea or says 想想有啥 idea、brainstorm 一下、有没有新 idea、下一步做什么、再挖掘点 novelty、挖点新意、"any ideas", "what should we try next". Writes the ideas the user keeps, and any change in how the project's method is stated, into the project's idea page. Does not propose ablation arms for comparisons the project already ran (ablation-planner, at paper stage) and does not edit the todo ledger (idea2todo). For a direction with no results yet, idea-creator.
---

# Ideas from results

An idea here is a new method that the project's own numbers point to. It has three parts: a reading of ours, a paper, and what to do.

**A contribution is a method that works, never a finding** (user ruling 2026-10-16, repeated 2026-11-29). A controlled comparison, an attribution of where a gain comes from, a failure breakdown, a negative result or "the bottleneck is not X" is evidence or motivation for a method. It is not an idea and not a contribution, however novel the comparison design is. This holds when the user asks which ideas count as contributions too: answer per method (which setting, against which baseline, what gain is significant), and list the analyses under the method they support. When no method has a significant gain yet, say so and name the reading that would give one. Do not offer the analysis in its place.

**When the readings are about a method that others also use, the contribution is the difference** (user ruling 2026-11-29). Do not stop at "this is prior work's method, we only measured it", and do not relabel the measurement as a method. Go through the nearest papers one by one and write down what our version does that theirs does not: who receives the feedback, what is and is not in the loop, where the budget is spent, what it leaves out, which settings it runs on unchanged. Those differences, written as design choices, are the method. Check each difference against all the near papers, not only the one it was written for: a property any of them has is not a difference (`research-paper-writing/references/contribution-list.md`, *Claim only what is new*). Each comparison the project ran then becomes the evidence for one design choice (the control arm shows the choice matters, the baseline pipeline shows the simpler design wins). Present it in that form: the method in one sentence, the differences per paper, the reading behind each choice, and where the gain is significant.

**A claim compares our method with other people's methods: faster or more accurate than theirs** (user ruling 2026-12-11). A row we built ourselves (same prompts, budget and components, one design switch changed) is an ablation, even when its form matches a published method's. It backs a design choice; it is never what a claim is measured against. Get the published method's score by the order in `shared-references/benchmarks.md` §3; proposing the idea needs no run of their code. The rerun on our own base model that §2 there asks for is a separate ledger row.

## Steps

1. **Mine the current results for novelty** (user ruling 2026-12-25). The round starts from the project's own numbers, and this step ends in a list of candidate method steps, each tied to one reading.
   - Find the pages: `python3 "<this skill's dir>/scripts/find_pages.py"`, run from the project's checkout, lists the todo ledger and the idea, contribution and novelty pages with their sizes, the paths the project's rule file names first, under `docs/` as well as at the repository root, and for a long page the line ranges to read one per call; for the ledger's outline, add `--ledger <ledger>`.
   - From the idea, contribution and novelty pages, write down which steps of the current method already have a precedent. What has none is the novelty the project holds now; the round has to add to it.
   - Go through the result pages, starting from their index. For each headline comparison note where it is significant, where it is not detected, where its direction differs between benchmarks, and anything that surprised (a cheap baseline that recovers most of a costly arm's gain, an arm that helps on one benchmark only).
   - Turn those readings into candidates by asking three questions:
     - Which design choice of ours already wins significantly, and does no near paper make it? It needs a statement and a novelty check, not a new run.
     - Which failure accounts for most of the lost cases, and does no step of the method act on it?
     - Which signal in the saved records separates right outputs from wrong ones, and does the method leave it unused? When the pages do not say, count it on the records; no cards are needed.
   - Strike what is already planned or turned down: the todo ledger, including claimed and shelved items, and the user's recorded rulings on direction. A claimed item's line can lag the work: before telling the user what state it is in (not launched, running, done), read the last comment on its issue or its run log.

2. **Read papers against those readings and candidates.** The project's own paper notes first, then search. Look for three kinds:
   - a paper that reports the opposite conclusion to one of our readings;
   - a paper whose finding would explain one of our readings;
   - a method from a neighbouring field that acts on the same observation.

   Before saying what a paper concludes, read the setup of the comparison it rests on (`/close-reading`). An abstract is not enough to call a conclusion opposite to ours, or to drop an idea as already done.

3. **Form the ideas** from the candidates that survive step 2. Shapes they take:
   - **Turn a discrepancy into a method.** A comparison is significant on one benchmark and undetected on another. State an account of why, and the change to the method that the account implies. Checking the account on artifacts already on disk is the first step of the idea.
   - **Take the other side of a paper.** A paper concludes the reverse of what we read, and the cell that would compare the two methods under our protocol is missing from our table. The idea is the method on our side of the disagreement.
   - **Act on the observation somewhere else.** If our numbers say where the errors come from, move the intervention: before generation instead of after it, into the interface the model writes against, or into the weights by using a costly arm's outputs as supervision for a cheap one.
   - **Reuse what the runs left behind.** Final outputs of a strong arm, or failure logs, as training data or as fixed guidance.

   Check every candidate before it reaches the user:

   | Check | Fails when | Then |
   |---|---|---|
   | Answers what the user asked | The user asked how to win or raise a score, and the idea only makes ours cheaper at equal accuracy, or moves the claim | List first the ideas that raise the score: which step loses, and whether any run has trained or changed it. A cheaper-at-equal-accuracy idea may follow them, not replace them. Do not advise the user to stop trying to win (user 2026-12-27; `/idea2todo`, *A method that loses now*) |
   | Comes from our results | With our reading removed, the idea reads the same | Drop it |
   | New method | It only attributes an existing comparison more finely, or reruns the same arms on another model | Drop it. If a table needs that cell, it is a todo item, with no idea attached |
   | Ends in a method that works | Its best outcome is a sentence of the form "we find that…" or "the gain comes from…", with no method that does better or costs less than a baseline | Drop it, or restate it as the method the finding would support and keep the finding as that method's first check |
   | Saves against the baseline as it is served | Its saving is fewer prompt tokens or a shorter context, against a baseline served with prefix caching | Recount the saving with the cache on before proposing it (`references/served-baseline.md`); if it vanishes, claim accuracy or a hard context limit, or drop it (user 2026-12-12) |
   | Its training data teaches the behaviour | It trains a model, and too few examples would pass its filter or show the step to be learned | Before proposing it, count both from existing records (`references/training-ideas.md`). If they are too few, change how the examples are made, or drop it |
   | Holds on more than one base model and benchmark | The reading behind it shows on one base model or one benchmark only, was counted on one only, or is given pooled over several | Count it on the saved records of every other base the project has run and every other benchmark it reports, before proposing it, and give the count per base and per benchmark (user 2027-01-01). If it stays with one base, drop it: a patch for one model is not a contribution, however large its gain there (user 2026-12-25). If it stays with one benchmark, say so first and do not recommend it on that reading alone. If the project has run one base or one benchmark only, say so under the idea's risk |
   | Works on tasks it was not built for | It hand-writes a rule for one kind of failure, or needs tuning per task or per benchmark | Restate it so that the model makes that choice from feedback it also has on an unseen task, and say how that will be checked. If it cannot be restated, say so and rank it last (user 2026-12-21, 2026-12-25) |
   | Not already planned | The ledger has it, open, claimed or shelved | Say so with its status. Bring a shelved one back only if its recorded reason no longer holds |
   | Not already published | Two or three searches, one of them for each main part of the idea by itself, find a paper that did it, or the authors of the benchmark or method the idea builds on name it as their next step (read their future-work paragraph) | Drop it, or state the difference in one sentence. For a stated next step, say who is likely to publish first and what of ours they do not have |
   | Worth its compute | A cheaper arm already in our tables gets most of what the idea could gain, or the nearest paper's reported gain is small next to the card-hours the idea needs | Keep it only in its cheapest form that still tests the claim, and rank it below ideas that read existing artifacts. Say this to the user, do not hide the idea |

4. **Present them.** Up to six ideas, numbered, the one or two you recommend first with the reason. One is enough when it answers the user's question, and so is an item the ledger already has. Do not fill the list with ideas you would tell the user not to do now: name those together in one line, with the reason. For each:
   - what to do, in one or two plain sentences a reader who has not opened the project's tables can follow: no issue numbers, table numbers or arm nicknames;
   - the reading it comes from, with the table or page;
   - the paper it leans on or argues with;
   - cost: reads existing artifacts, a new row in an existing table, or training. For anything that uses cards, give card-hours by card type, worked out from a run the project has already timed (name the run), and split into data generation, training and evaluation. If nothing comparable was timed, write "not measured";
   - what the compute buys: first the net gain, against the best configuration the project already has on that benchmark, not against the arm the change started from (a gain that only wins back what our own earlier change lost is not a gain). Then the most the idea could gain, bounded by our own tables (the costly arm it imitates is the ceiling, the cheapest arm that already recovers part of that gain is the bar to clear) and by what the nearest paper reports for the same move. Put gain and card-hours side by side so the user can compare ideas;
   - the main risk. If the method would directly optimise what a benchmark audits, say that the gain has to show on a benchmark that does not audit it.

   Order the list by what each idea could gain per card-hour, zero-GPU ideas first (user ruling 2026-11-29: "is it worth this much compute?"). Do not set a cut-off yourself; the user decides. Also name the idea with the largest possible gain, even when its card-hours rank it low.

   An idea whose first step uses no cards (a reading of existing artifacts that tells whether the idea can work) gets that step done in this round, before asking, under the project's ledger and claim rules; its reading goes into the list. Pick the reading that could kill the idea, not one that only sizes its data; an idea whose estimate from this reading stays below the project's best configuration on that benchmark is not the one you recommend. When no idea clears that, say so instead of recommending the nearest one. Do not ask whether to run it (user 2026-12-07).

   Ask which ones to keep. Apart from those readings, change nothing on disk before the user replies.

5. **Take the reply.**
   - Update the project's idea page (user ruling 2026-11-29). Follow that page's own writing rules.
     - An idea the user keeps goes in once, under the direction it belongs to: what to do, the reading it comes from, the paper, the main risk. One the user turns down goes in as one line with the user's reason, so the next round does not propose it again.
     - If the round changed how the project's method is stated (the differences from prior work, which readings back which design choice), rewrite the page's statement of the direction to match.
     - Adding, dropping or rewriting an item on the contribution page stays the user's; readings and scope there follow the project's own rules. Draft an entry only when the user asks, and mark it as a draft.
   - Run `/novelty-check` on the ideas the user keeps, without waiting to be asked, unless the reply says otherwise (user ruling 2026-12-07).
   - The todo ledger is not edited here. After the novelty check, run `/idea2todo` in the same session for the kept ideas only, without asking whether to write them. Per-idea verdicts go to it; it turns the kept ideas into items that point at the idea page.
   - A reason the user gives for turning several down ("these are ablations", "anything that does not use the feedback loop?") is a constraint. Produce a second round under it. Do not argue for the first round.
