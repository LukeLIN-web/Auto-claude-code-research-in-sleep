---
name: idea2todo
description: Turn the user's verdicts on a list of ideas into the project's todo ledger. A feasible idea becomes a few ordered todo items, an infeasible one is recorded as shelved with its scope and reason, and open items the new direction no longer needs are proposed for shelving. Use after genidea, or when the user types idea2todo or says 写到 todo、把这几个 idea 落成 todo、更新 todo、照这个砍、哪些可以砍掉、"turn these into todos". Not for designing the experiment itself (experiment-plan).
---

# Idea to todo

The ledger holds work someone can claim. The idea page holds why the direction exists. This skill writes both from the user's verdicts, and follows the project's own rules for the ledger's format, claim marks, issues and commits. Find the ledger and the idea page in the order `/genidea` step 1 gives (`../genidea/SKILL.md`); do not assume the repository root.

## Steps

1. **Map the user's reply to the ideas.** For each idea: kept, turned down, or unclear. Quote the user's words and the date in the entry you write. Where you had to read a short reply ("ok", "可以") as "write it", say in the entry that this is your reading.

   When the skill is called with no idea list (none in the conversation, none named), the ideas are the ones the project is pushing now: the candidates on its contribution page and the directions its idea page records as approved. Their verdicts are the ones already recorded there. Do not ask the user for a list. Run the remaining steps on them: for each, check the ledger has a next item someone can claim or is working, add what is missing, and sweep the rest.

   Then think about what comes next: read the latest results on each of these ideas: every commit since the previous idea2todo run (`git log -i --grep=idea2todo -1` gives its date; the ledger's own last change is no cutoff, since claim marks move it all day), listed with `git log --since=<that date> --format='%h %ad %s' --name-only -- <result dir> <idea page>`, the answer lines of each result page those commits touched, and the last comment on each open issue and propose the next steps they call for, cheapest first, each with the reading it rests on, its room and what it costs. Reporting that every idea already has an item is not the end of the run. Which proposals are written straight into the ledger and which go to the user first is *When to ask*, in step 3.

2. **Check whether each kept idea can be done now.** Look the facts up; do not estimate them.

   | Fact | Where to look |
   |---|---|
   | Data | Is there a training split disjoint from the development and test items, and is it large enough |
   | Infrastructure | Does the training or serving setup exist, on which cards, owned by whom |
   | Dependencies | Does it need a reading that is not out yet, or a release that has not happened |
   | Prior work | Has a paper already done it (the full check is the first todo item, this is a quick search) |
   | Evaluation boundary | Does the method touch what the benchmark scores |
   | Compute against gain | Card-hours by card type for data generation, training and evaluation, from a run the project has timed. Beside it, the most the idea could gain: the ceiling and the cheaper arm to beat from our own tables, and what the nearest paper got for the same move |

3. **A feasible idea becomes several items.** Cut it where a step's result decides whether the next step runs, and where a different session could claim the step. The usual order:
   1. novelty check, naming the nearest papers to tell apart;
   2. a reading of existing artifacts that sizes the room for the idea or fixes what the method contains (no GPU);
   3. the design page, then the launch as a new row of an existing table, paired with the arms already there under that table's protocol;
   4. a question to the user, only for a step above 4 H100 card-hours.

   Put the cheapest step that could show the idea is not worth its compute before any step that spends cards, and size the first launch as the smallest one that still tests the claim (one arm, one benchmark); control arms a reviewer might want are later items, each with its own card-hours. Every item that uses cards states its card-hours and their source.

   **When to ask.** An item that costs up to 4 H100 card-hours is written straight into the ledger and reported afterwards; that includes everything that uses no cards (readings of existing artifacts, novelty checks, CPU-only replays), and it is launched without asking once its preconditions hold. Ask the user only about items above 4 H100 card-hours: a numbered list with card-hours beside the possible gain and your recommendation, written after the reply (user rulings 2026-11-29: 「以后零gpu的都直接写， 只问我要gpu的」, then 「不到1 个H100 卡时 就直接发把， 只问我超过4 h100 卡时的」; 2026-11-30, on items between 1 and 4: 「直接发」). An item that waits on another reading is written with that condition; if it will cost more than 4 H100 card-hours, the question goes to the user when it opens.

   An idea that is only a reading of existing artifacts is one item. Each item states:
   - what is done and against what it is compared;
   - the reading it rests on, by table or page;
   - what blocks it, and its stop condition ("if the room is small, do not launch").

   If the idea is a method direction and the project keeps an idea page, point the items to its entry there. `/genidea` writes that entry when it takes the user's reply; add it here only if it is missing.

4. **An idea that cannot be done now is shelved, not dropped.** Write it in the ledger's shelved section with:
   - scope: the whole direction, this recipe, or this round;
   - reason: missing data, missing infrastructure, a dependency, cost or priority. Say plainly that it is not negative evidence;
   - what would reopen it.

   When an item above 4 H100 card-hours is large next to the possible gain (a cheaper arm already recovers most of it), do not decide alone. Show the user the two numbers side by side with your recommendation, and write the item or the shelving after the reply (user ruling 2026-11-29: the ledger has to weigh gain against compute).

   An idea the user turned down as uninteresting is not written anywhere in the ledger.

5. **Sweep the open items against the new direction.** A change of direction leaves items that no longer matter.
   - Unclaimed open items: give the user one table (item, status, keep or shelve or later, reason). Shelve after the user agrees, with scope and reason as in step 4. If the item has an issue, leave a note there and keep the issue open. Update any ordering line the ledger keeps at its top.
   - Claimed items: do not edit them. List them with your view. A claimed line can lag its issue; read the issue's last comment before giving your view. If the user cuts one, tell the session that holds it.
   - Items already shelved and items waiting on an outside release: leave as they are.

6. **Commit and report.** Commit under the project's rules. Report three lists: items added (grouped by idea), items shelved, and items in other sessions' hands that wait for the user.
