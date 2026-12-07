---
name: idea2todo
description: Turn the user's verdicts on a list of ideas into the project's todo ledger. A feasible idea becomes a few ordered todo items, an infeasible one is recorded as shelved with its scope and reason, and open items the new direction no longer needs are proposed for shelving. Use after genidea, or when the user types idea2todo or says 写到 todo、把这几个 idea 落成 todo、更新 todo、照这个砍、哪些可以砍掉、空卡怎么用上、有啥某类卡可以做的、"turn these into todos". Every run also reads the card board and works out what the free cards can run. Called with no idea list, it works on the ideas the project already has, and thinks of a new one only when free cards have no fitting item or empty cell. Not for designing the experiment itself (experiment-plan).
---

# Idea to todo

The ledger holds work someone can claim. The idea page holds why the direction exists. This skill writes both from the user's verdicts, and follows the project's own rules for the ledger's format, claim marks, issues and commits. Find the ledger and the idea page with `python3 "$(readlink -f "<this skill's dir>")/../genidea/scripts/find_pages.py"`, run from the project's checkout as the first command; it prints each page's path and size. Do not assume the repository root, and do not open genidea's text for the lookup.

## Steps

1. **Map the user's reply to the ideas.** For each idea: kept, turned down, or unclear. Quote the user's words and the date in the entry you write. Where you had to read a short reply ("ok", "可以") as "write it", say in the entry that this is your reading.

   When the skill is called with no idea list (none in the conversation, none named), the ideas are the ones the project is pushing now: the candidates on its contribution page and the directions its idea page records as approved. Their verdicts are the ones already recorded there. Do not ask the user for a list. Everything the run proposes is a next step of one of these ideas; the one place it thinks of a new idea is step 6 (user 2026-12-01: 「这个skill 默认就是 根据项目已经提出的想法进行工作」「更新skill， 默认 不给idea」「可以提新idea。 只是默认不给。」「也不是我要了才提， 是 没有合适的格时 想一想 。」). Run the remaining steps on them: for each, check the ledger has a next item someone can claim or is working, add what is missing, and sweep the rest.

   A ledger longer than about 50 KB does not fit in one read. Read its outline first (`grep -n '^#\+ \|^ *- \[ \]' <ledger> | cut -c1-300`), then only the sections of the ideas the run works on.

   Then think about what comes next: read the latest results on each of these ideas: every commit since the previous idea2todo run (`git log -i --grep=idea2todo -1` gives its date), listed with `git log --since=<that date> --format='%h %ad %s' --name-only -- <result dir> <idea page>`, the answer lines of each result page those commits touched, and the last comment on each open issue and propose the next steps they call for, cheapest first, each with the reading it rests on, its room and what it costs. Before proposing a step, search the result pages for it: the project may have measured that lever already. Reporting that every idea already has an item is not the end of the run, and neither is a run with no new readings or no free card: full cards decide when an item launches, not whether it is written (user 2026-12-01: 「你要思考啊.」「不要因为没有空卡 就不 todo, 要思考以后.」). Plan forward from the readings that are due:
   - For each, note which item gives it and when (from its run log), and what each outcome opens or stops. Write the branch into the ledger now: the item it opens, with its gate, and where a branch leaves a card type with nothing to run, say so in the queue (step 7).
   - The parts of a queued item that need no card (building samples, copying launch files, a design page frozen before the reading) become items of their own that go ahead now, so the item launches the moment its gate opens or its cards free up, rather than holding the cards while a session prepares. Which proposals are written straight into the ledger and which go to the user first is *When to ask*, in step 3.

   Then work out how to raise our scores on the benchmarks the project is compared on. Do this on every run, not only when the user asks for it (user 2026-12-05: 「更新 idea2todo, 就是应该思考怎么提高这些 benchmark」). Open the project's table of the scores of prior work (the one the method has to beat). It is on the contribution page, which may be an HTML page `/paper-readiness-page` builds; `find_pages.py` lists it. If the project has no such table yet, the first item is to build it: for each of the nearest papers on the project's novelty pages, which benchmarks it reports and its scores there. Each benchmark's table there ends in our own rows. Read every cell of them: a cell marked not measured is a test we have not run. For each such cell, name the ledger item that fills it (open, claimed or queued); where there is none, write one through steps 2 and 3, under that table's protocol; or say why the cell stays empty (the protocol cannot be matched, the row needs training the method does not do, the user ruled the entry out). The report lists every empty cell with that answer (user 2026-12-07: 「idea2todo 就应该读 [the contribution page]，看看还有哪些没测」). An entry whose model we can no longer call is still compared against: its printed number stays side by side only, and the item runs that entry's method, where released, on the same items with a model we can call, as the same-protocol row beside ours. A part of the setup whose model the metric depends on (the generator that revises, the executor whose resolve rate is scored) is reproduced only where its weights are open; where neither holds, that is the reason the cell stays empty (user 2026-12-07: 「但是感觉很难对比啊, 因为他们用的模型都用不了了.」; the rerun-with-our-model answer is this skill's reading). Where our row has numbers, for each benchmark and column, put our best row beside the best entry the project compares against. Start where the gap is largest and the cause is something the project can change itself. Propose the steps that close it, cheapest first:
   - Our own failed episodes on that benchmark may never have been broken down: at which step the episode first fails, in which primitive or module, with which failure class. If so, that breakdown is the first item. It uses no cards, and it decides what the method's next round changes.
   - A component that fails on most of its calls, whichever model calls it, is at fault itself, not the model. Classify its errors first. Then send the fix through the method's own improvement loop if the method is one; otherwise propose a hand fix.
   - A gap caused by the protocol (the instruction file, the attempts per episode, the time limit, settings that differ from the other entries) cannot be closed this way. Give it in the report with its reading. Do not change a protocol the user has fixed. When the gap comes from a defect in a released file (an instruction that leaves out the goal, a reversed direction), report how many items it hits and put the corrected run to the user as an option.
   - An entry the user has ruled out of the comparison is not a target.

   Each of these steps goes through steps 2 and 3 like any other item, and names the idea whose method it advances.

2. **Check whether each kept idea can be done now.** Look the facts up; do not estimate them.

   | Fact | Where to look |
   |---|---|
   | Data | Is there a training split disjoint from the development and test items, and is it large enough |
   | Infrastructure | Does the training or serving setup exist, on which cards, owned by whom |
   | Dependencies | Does it need a reading that is not out yet, or a release that has not happened |
   | Prior work | Has a paper already done it (the full check is the first todo item, this is a quick search) |
   | Decision already made | Can the result still change the decision the item names? If the user has already said which way they will go, or the result pages of the user's other repositories already measure the same switch, it cannot: give the user that reading and a recommendation instead of adding the item (user 2026-12-05, stopping an item that tested whether turning a model's thinking off costs success: 「感觉没必要？ 为啥不直接开思考， 肯定会掉点啊我们不是 还有[another project]做过实验了」) |
   | Evaluation boundary | Does the method touch what the benchmark scores |
   | Compute against gain | Card-hours by card type for data generation, training and evaluation, from a run the project has timed. Beside it, the most the idea could gain: the ceiling and the cheaper arm to beat from our own tables, and what the nearest paper got for the same move |

3. **A feasible idea becomes several items.** Cut it where a step's result decides whether the next step runs, and where a different session could claim the step. The usual order:
   1. novelty check, naming the nearest papers to tell apart;
   2. a reading of existing artifacts that sizes the room for the idea or fixes what the method contains (no GPU);
   3. the design page, then the launch as a new row of an existing table, paired with the arms already there under that table's protocol;

   Put the cheapest step that could show the idea is not worth its compute before any step that spends cards, and size the first launch as the smallest one that still tests the claim (one arm, one benchmark); control arms a reviewer might want are later items, each with its own card-hours. Every item that uses cards states its card-hours and their source.

   **When to ask.** Every item is written straight into the ledger and reported afterwards, whatever its card-hours, and launched without asking once its preconditions hold and any card can take it: a free card, or one it fits on sharing. Items that use no cards (readings of existing artifacts, novelty checks, CPU-only replays) always go ahead. When every card is full, the item is queued in the ledger with what it waits for, and nobody is asked (user 2026-11-30: 「更新skill， 加一些任务排队啊， 这样我就可以睡觉了」「就写到todo就行了」; that a full board means queue, not ask, is this skill's reading of it). What stays the user's is in step 7.

   An idea that is only a reading of existing artifacts is one item. Each item states:
   - what is done and against what it is compared;
   - the reading it rests on, by table or page;
   - what blocks it, and its stop condition ("if the room is small, do not launch").

   If the idea is a method direction and the project keeps an idea page, point the items to its entry there. `/genidea` writes that entry when it takes the user's reply; add it here only if it is missing.

4. **An idea that cannot be done now is shelved, not dropped.** Write it in the ledger's shelved section with:
   - scope: the whole direction, this recipe, or this round;
   - reason: missing data, missing infrastructure, a dependency, cost or priority. Say plainly that it is not negative evidence;
   - what would reopen it.

   When an item's card-hours are large next to the possible gain (a cheaper arm already recovers most of it), do not shelve it alone: put the two numbers side by side in the item and in the report, with your recommendation (user ruling 2026-11-29: the ledger has to weigh gain against compute).

   An idea the user turned down as uninteresting is not written anywhere in the ledger.

5. **Sweep the open items against the new direction.** A change of direction leaves items that no longer matter.
   - Unclaimed open items: give the user one table (item, status, keep or shelve or later, reason). Shelve after the user agrees, with scope and reason as in step 4. If the item has an issue, leave a note there and keep the issue open. Update any ordering line the ledger keeps at its top.
   - Claimed items: do not edit them. List them with your view. A claimed line can lag its issue; read the issue's last comment before giving your view. If the user cuts one, or answers a question its holding session put to them, send that session a message with the verdict as well as recording it: a session stopped on a user decision wakes on a message, not on a ledger or issue edit.
   - Items already shelved and items waiting on an outside release: leave as they are.

6. **Start from the free cards and work out what can run on them.** Do this on every run, and first when the user asks what a card type could do (空卡怎么用上、有啥 L40S 可以做的). The ledger alone does not show it: an item can be ready while the card type it names is full and another type sits idle.
   - Read the project's card board, every host, not only the machine the session is on; where the board script prints a line of free cards, go by that line. The board script is the one the project's rules name. Where they name none, it is `board_gpus.py` of the `gpu-priority` skill; do not search the disk for it:

     ```bash
     python3 "$(ls ~/.claude/skills/gpu-priority/scripts/board_gpus.py ~/.claude/plugins/cache/*/*/*/skills/gpu-priority/scripts/board_gpus.py 2>/dev/null | head -1)"
     ```

     Run it from the project's checkout, which holds the fleet config it reads. If it answers that no fleet config was read, set `HUMANIZE_FLEET_CONFIG` to the config its message asks for and run it again. If it lists fewer hosts than the fleet has, say so in the report. Write down the free cards by type and host, who is queued for them, and any host that only takes work that can be interrupted. A card the board shows with no job and no claim is free, whatever an earlier note says about whose cards they are.
   - Match them to the ledger, in this order:
     1. an open, unclaimed item whose preconditions hold and that fits the free type. It is launched or left for the dispatcher under *When to ask*;
     2. an item written for a card type that is full. Check whether it runs on the free type: the model fits (one card, or several in parallel), the project has a parity reading for that model on that type, or the rows are compared only with each other and need none. If so, rewrite its card line;
     3. a launch of ours already running on the free type. More server copies on the same type change only how the result is obtained, so they need no rerun. Do not touch another session's launch: tell the user, and pass it to the holding session when they agree;
     4. an item waiting on a reading. Name the reading and who holds it, so the cards are taken the moment it lands.
   - If nothing in the ledger can take the cards, propose items that can, from the ideas the run is working on first. Start from what runs on that type today (which models serve on it, which benchmarks score on CPU only) and look for the empty cells those can fill in the tables of those ideas: a comparison not detected on one benchmark and never run on another, a method read on one base model only. Each proposal goes through steps 2 and 3 like any other item. If no such cell fits, think of a new idea that runs on those cards, the way `/genidea` forms and checks one (from our readings and a paper, a method not a finding, not already planned or published), and present it with its card-hours and possible gain for the user to keep or turn down; it enters the ledger only after the user keeps it. If none passes those checks, report the cards as idle with the reason. The reason is a fact you looked up, not a guess at setup cost: what each queued item needs per card, and whether that card type would take any of it sooner. An item the user shelved is not reopened because cards are free: when the reason was cost, list it for the user with the changed cost. List it for the user in the same way when its recorded reason no longer bears on what the item would now support.
   - Free cards do not last. Read the board again right before launching or handing cards to a session. Report what was free at that reading and its time, in the report only. The ledger says what each item needs (card type, count, memory, card-hours) and never which cards are free or who is on them: a copy there goes stale and gets read in place of the board (user 2026-12-01: 「台账是不是不应该写 GPU 情况？」).

7. **Leave a queue that runs while the user is away.** Do this on every run; when the user says they are going to sleep, size it for the night. The queue is ledger items only: this session hangs no card waiter, opens no session and launches nothing, unless the user asks for that.
   - For each card type, write down the item that holds those cards now, when it ends (from the run log's rate, or "unknown"), and which item takes them next. A card type with nothing after the current item gets a queued item, or a reason.
   - Order: the next steps of the direction the user is pushing, then ready rows of existing tables, then fill work that can be interrupted and resumed and hands the cards back when an earlier item needs them. Fill work is marked as such.
   - A queued item must run from start to finish without a question. Besides what step 3 asks for, it states: what it waits for (an item done, a reading on a named page, a card type); a rule, written now, for every fork it would otherwise stop at (which data first, what counts as "it worked": significance, under the project's rule); what to do when the step before it fails or a stop condition fires; and who hands over. Either the session that finishes the previous item claims this one too, or it writes the outcome into this item's line, so that the dispatcher sees the line change. A condition that no session is told to report on is a queue that stops.
   - Forks whose answer the user has already given go in with the user's words. A rule the session sets is marked as the session's reading.
   - A test set read is queued like any other item once its candidate passes on the development set, under the project's once-per-candidate rule; the user does not name it (user 2026-12-01: 「测试集以后不要我点名.」).
   - Last in the order: an item that only carries a claim of equal accuracy at lower cost to another benchmark or base model. Such a claim usually holds there and has little room (user 2026-12-01: 「「一样准、更省」 加个 benchmark 一般是没问题的, 余量小, 这种就应该最后做.」).
   - Never queued: a change to a frozen criterion, judge or protocol, an item the user shelved or turned down, a purchase, a deletion, anything posted outside. Collect these in one block of the report with a recommendation each, for when the user is back.

8. **Commit and report.** Commit under the project's rules. Report six lists: the free cards and what each group is put to (or why nothing can take them), the empty cells of our rows in the prior-work tables with the item that fills each or why none does (step 1), items added (grouped by idea), items shelved, the queue (card type, what runs now, what takes it next), and items in other sessions' hands that wait for the user. Each entry in that last list names the session holding it, by the name it is reached at (from the item's claim or its issue's start comment), and where its question is written (the issue or the ledger line), so the user knows where to go and answer. An entry no session holds, such as a step only the user can take, says so (user 2026-12-04: 「以后汇报 在别的会话手里、等你定的 能不能 加个 会话， 我就知道去哪里看」).
