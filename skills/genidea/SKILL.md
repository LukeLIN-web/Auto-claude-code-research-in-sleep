---
name: genidea
description: Propose new research ideas for a project that already has results. Every idea starts from one of the project's own readings and a paper read against it. Use when the user types genidea or says 想想有啥 idea、brainstorm 一下、有没有新 idea、下一步做什么、"any ideas", "what should we try next". Does not propose ablation arms for comparisons the project already ran (ablation-planner, at paper stage) and does not edit the todo ledger (idea2todo). For a direction with no results yet, idea-creator.
---

# Ideas from results

An idea here is a new method or a new claim that the project's own numbers point to. It has three parts: a reading of ours, a paper, and what to do. Another arm that splits an existing comparison more finely is an ablation, and is out of scope.

## Steps

1. **Read what the project has measured.**
   - The result pages, starting from their index. For each headline comparison note where it is significant, where it is not detected, where its direction differs between benchmarks, and anything that surprised (a cheap baseline that recovers most of a costly arm's gain, an arm that helps on one benchmark only).
   - The idea or contribution page, for what the project currently claims.
   - The todo ledger, including claimed and shelved items, and the user's recorded rulings on direction. These say what is already planned and what the user has turned down.

2. **Read papers against those readings.** The project's own paper notes first, then search. Look for three kinds:
   - a paper that reports the opposite conclusion to one of our readings;
   - a paper whose finding would explain one of our readings;
   - a method from a neighbouring field that acts on the same observation.

   Before saying what a paper concludes, read the setup of the comparison it rests on (`/close-reading`). An abstract is not enough to call a conclusion opposite to ours.

3. **Form the ideas.** Shapes that come out of step 1 and 2:
   - **Explain a discrepancy.** A comparison is significant on one benchmark and undetected on another. State an account that can be checked, preferably by reading artifacts already on disk.
   - **Take the other side of a paper.** A paper concludes the reverse of what we read, and the cell that would compare the two approaches under our protocol is missing from our table.
   - **Act on the observation somewhere else.** If our numbers say where the errors come from, move the intervention: before generation instead of after it, into the interface the model writes against, or into the weights by using a costly arm's outputs as supervision for a cheap one.
   - **Reuse what the runs left behind.** Final outputs of a strong arm, or failure logs, as training data or as fixed guidance.

   Check every candidate before it reaches the user:

   | Check | Fails when | Then |
   |---|---|---|
   | Comes from our results | With our reading removed, the idea reads the same | Drop it |
   | New method or claim | It only attributes an existing comparison more finely, or reruns the same arms on another model | Drop it. If a table needs that cell, it is a todo item, with no idea attached |
   | Not already planned | The ledger has it, open, claimed or shelved | Say so with its status. Bring a shelved one back only if its recorded reason no longer holds |
   | Not already published | Two or three searches find a paper that did it | Drop it, or state the difference in one sentence |
   | Worth its compute | A cheaper arm already in our tables gets most of what the idea could gain, or the nearest paper's reported gain is small next to the card-hours the idea needs | Keep it only in its cheapest form that still tests the claim, and rank it below ideas that read existing artifacts. Say this to the user, do not hide the idea |

4. **Present them.** Four to six ideas, numbered, the one or two you recommend first with the reason. For each:
   - what to do, in one line;
   - the reading it comes from, with the table or page;
   - the paper it leans on or argues with;
   - cost: reads existing artifacts, a new row in an existing table, or training. For anything that uses cards, give card-hours by card type, worked out from a run the project has already timed (name the run), and split into data generation, training and evaluation. If nothing comparable was timed, write "not measured";
   - what the compute buys: the most the idea could gain, bounded by our own tables (the costly arm it imitates is the ceiling, the cheapest arm that already recovers part of that gain is the bar to clear) and by what the nearest paper reports for the same move. Put gain and card-hours side by side so the user can compare ideas;
   - the main risk. If the method would directly optimise what a benchmark audits, say that the gain has to show on a benchmark that does not audit it.

   Order the list by what each idea could gain per card-hour, zero-GPU ideas first (user ruling 2026-11-29: after a prelaunch check came back with a large compute bill, "is it worth this much compute?"). Do not set a cut-off yourself; the user decides.

   Ask which ones to keep. Change no ledger and no idea page in this skill.

5. **Take the reply.**
   - Per-idea verdicts go to `/idea2todo`.
   - A reason the user gives for turning several down ("these are ablations", "anything that does not use the feedback loop?") is a constraint. Produce a second round under it. Do not argue for the first round.
   - If that reason is a standing preference, save it to memory.
