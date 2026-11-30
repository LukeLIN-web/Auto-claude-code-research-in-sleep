---
name: idea2todo
description: Turn the user's verdicts on a list of ideas into the project's todo ledger. A feasible idea becomes a few ordered todo items, an infeasible one is recorded as shelved with its scope and reason, and open items the new direction no longer needs are proposed for shelving. Use after genidea, or when the user types idea2todo or says 写到 todo、把这几个 idea 落成 todo、更新 todo、照这个砍、哪些可以砍掉、空卡怎么用上、有啥某类卡可以做的、"turn these into todos". Every run also reads the card board and works out what the free cards can run. Not for designing the experiment itself (experiment-plan).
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
   4. a question to the user, only when the step is ready and every card is full.

   Put the cheapest step that could show the idea is not worth its compute before any step that spends cards, and size the first launch as the smallest one that still tests the claim (one arm, one benchmark); control arms a reviewer might want are later items, each with its own card-hours. Every item that uses cards states its card-hours and their source.

   **When to ask.** Every item is written straight into the ledger and reported afterwards, whatever its card-hours, and launched without asking once its preconditions hold and any card can take it: a free H100, or another card type it fits on, alone or sharing a card (re-read the board at that moment; a change of card type is checked for numerical parity first, under the project's rule for that). Items that use no cards (readings of existing artifacts, novelty checks, CPU-only replays) always go ahead. Ask the user only when an item is ready and every card is full: name the item, its card-hours beside the possible gain, what holds the cards, and your recommendation (user rulings 2026-11-30: 「4 个 太小了， 改成没卡 报我把， 要是有h100空着就不报我」, then 「但是没 h100, 有 L40s […] 能叠上去的时候也 不问, 只有满卡了再问.」, replacing the 4 H100 card-hour line of 2026-11-29). An item that waits on another reading is written with that condition.

   An idea that is only a reading of existing artifacts is one item. Each item states:
   - what is done and against what it is compared;
   - the reading it rests on, by table or page;
   - what blocks it, and its stop condition ("if the room is small, do not launch").

   If the idea is a method direction and the project keeps an idea page, point the items to its entry there. `/genidea` writes that entry when it takes the user's reply; add it here only if it is missing.

4. **An idea that cannot be done now is shelved, not dropped.** Write it in the ledger's shelved section with:
   - scope: the whole direction, this recipe, or this round;
   - reason: missing data, missing infrastructure, a dependency, cost or priority. Say plainly that it is not negative evidence;
   - what would reopen it.

   When an item's card-hours are large next to the possible gain (a cheaper arm already recovers most of it), do not shelve it alone: put the two numbers side by side in the item and in the report, with your recommendation (user ruling 2026-11-29: the ledger has to weigh gain against compute). Whether it waits for the user is decided by free cards, as in *When to ask*.

   An idea the user turned down as uninteresting is not written anywhere in the ledger.

5. **Sweep the open items against the new direction.** A change of direction leaves items that no longer matter.
   - Unclaimed open items: give the user one table (item, status, keep or shelve or later, reason). Shelve after the user agrees, with scope and reason as in step 4. If the item has an issue, leave a note there and keep the issue open. Update any ordering line the ledger keeps at its top.
   - Claimed items: do not edit them. List them with your view. A claimed line can lag its issue; read the issue's last comment before giving your view. If the user cuts one, tell the session that holds it.
   - Items already shelved and items waiting on an outside release: leave as they are.

6. **Start from the free cards and work out what can run on them.** Do this on every run, and first when the user asks what a card type could do (空卡怎么用上、有啥 L40S 可以做的). The ledger alone does not show it: an item can be ready while the card type it names is full and another type sits idle.
   - Read the project's card board, every host, not only the machine the session is on. Write down the free cards by type and host, who is queued for them, and any host that only takes work that can be interrupted.
   - Match them to the ledger, in this order:
     1. an open, unclaimed item whose preconditions hold and that fits the free type. It is launched or left for the dispatcher under *When to ask*;
     2. an item written for a card type that is full. Check whether it runs on the free type: the model fits (one card, or several in parallel), the project has a parity reading for that model on that type, or the rows are compared only with each other and need none. If so, rewrite its card line;
     3. a launch of ours already running on the free type. More server copies on the same type change only how the result is obtained, so they need no rerun. Do not touch another session's launch: tell the user, and pass it to the holding session when they agree;
     4. an item waiting on a reading. Name the reading and who holds it, so the cards are taken the moment it lands.
   - If nothing in the ledger can take the cards, propose items that can. Start from what runs on that type today (which models serve on it, which benchmarks score on CPU only) and look for the empty cells those can fill in the project's tables: a comparison not detected on one benchmark and never run on another, a method read on one base model only. Each proposal goes through steps 2 and 3 like any other idea. An item the user shelved is not reopened because cards are free: when the reason was cost, list it for the user with the changed cost.
   - Free cards do not last. Read the board again right before writing a card count into an item, launching, or handing cards to a session. Report what was free at that reading and its time.

7. **Commit and report.** Commit under the project's rules. Report four lists: the free cards and what each group is put to (or why nothing can take them), items added (grouped by idea), items shelved, and items in other sessions' hands that wait for the user.
