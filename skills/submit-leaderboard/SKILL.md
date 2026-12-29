---
name: submit-leaderboard
description: "Put a project's method on a public leaderboard: find the boards that take outside submissions, check the route at its primary source, then prepare the files and the public text, post after the user has read that text, and update the entry later. Use when the user says 有啥公开榜单可以刷、刷榜、能上哪个榜、有没有 leaderboard、怎么提交上榜、能排第几、交榜单、交一版、给榜单主办方写邮件、更新榜单上的成绩、榜单成绩能不能写进论文, \"which leaderboards can we submit to\", \"is there an open leaderboard for X\", \"submit to the leaderboard\". Not for choosing the paper's benchmarks (shared-references/benchmarks.md), checking novelty (novelty-check), or releasing code, data or weights (how2opensource)."
argument-hint: "[task or field, or the board to submit to]"
allowed-tools: Bash(*), Read, Grep, Glob, WebSearch, WebFetch
---

# Submit to a leaderboard

A board counts only if a system built by someone outside the maintainers can get a row on it.

Board not chosen yet: start at *Find a board*. The user names a board: do steps 3 and 6 for that board, then *Submit*.

## Find a board

1. **Write down what the project can hand in**: the output artifact (video, STEP file, code, answers), the base model, and whether the contribution is a model or a system around a model. A board that accepts only model names cannot rank a harness. If the project has both a released system and an unreleased one, look for boards for the released one first: its entry has nothing left to give away.

2. **Collect candidates** from all of these, since each misses boards the others have:
   - the project's own benchmark notes. Grep for the local words for leaderboard, submit, held-out. A note may be older than the board: a closed version, a new intake. Grep the todo ledger for the same benchmarks too: one the user already shelved is reported with that ruling and its reason, not recommended as new;
   - web search, one query per task type the project covers, with "leaderboard" and "submit" in it;
   - Hugging Face Spaces: `https://huggingface.co/api/spaces?filter=leaderboard&search=<keyword>&full=true`, one keyword per call. Tags such as `submission:automatic` and `test:private` state the route, but few Spaces carry them, so a missing tag means nothing;
   - neighbouring tasks the method already runs on, not only the project's headline task.

3. **Check the route at its primary source**: the README, CONTRIBUTING or submission page of the benchmark's own repository, or the Space's source files. For each candidate record:
   - how a row gets on: upload (with a token, or only by the user logged in to the site in a browser), pull request or issue, email, or none;
   - which version takes submissions now. Older versions are often closed while their pages stay up;
   - what is handed in (artifacts, raw outputs, a full run on their harness) and who scores it;
   - whether a custom harness and an open-weight or fine-tuned model are allowed. "Not stated" is an answer; write it;
   - whether our system fits as it is: the same hardware or environment, every input it needs, tasks its tools can do, and no training on the board's own data before scoring. When one of these fails, see whether the maintainers have the missing part, such as their own fine-tuned copy of the base model our system calls. If not, report the board as a poor fit, with the reason, and draft no message;
   - whether the same system can be submitted again or its entry replaced: look for a stated rule, several rows from one submitter, or an earlier issue or pull request that replaced a result. Write "not stated" when none is found;
   - what the board makes public or hands to its maintainers besides the score: trajectories, prompts, logs, raw model output, the agent's code;
   - whether the ground truth is held out, and terms that bind the project (evaluation only, no training on the cases);
   - proof that intake works: a row or a merged submission from someone who is not a maintainer, with its date.

4. **Read the rows, from data rather than from the page.** Leaderboard pages often render by script and come back empty; the rows usually sit in a results file in the repository or a submissions dataset. From it take the number of scored rows, the top, the maintainers' baselines, and every row on our base model or its size class.

   **Then compute where each of our systems would rank**, overall and in its track or group, with our row counted in. Do it the way the page does for the view it opens on: which items it averages, whether an item without a result counts as zero, how it groups rows. If a rule or the maintainers decide the group, give the rank in each possible one. Quote our own score beside a board only when it was produced by that board's scorer on that board's items; otherwise say it was not measured.

5. **Look for what makes a rank worth little**:
   - many submissions against one small fixed test set, or names that show tuning on the returned scores (per-item stitching, "best of" merges, partial runs);
   - top rows tied or at the ceiling;
   - tiers: an unreviewed row and a validated one are not the same claim. Say which one we would get and how to be promoted;
   - the same items as another board on the list. One of the two is enough, and a low rank on one predicts a low rank on the other.

6. **Say whether the score can go into the paper** (user 2026-12-22). Getting a row and getting evidence are separate questions. Name the paper first: a score belongs to the paper of the system that was run, and a paper already submitted takes it only in a version still open to changes. Then give each board one verdict:
   - **Already in the paper**: the board scores a benchmark the paper runs, so our entry adds no evidence. Other systems' rows can be copied from the board as reported rows. Our number beside them covers the board's full item set and trials per item; if ours is a sample, print the full run instead or say in the caption that it is a sample.
   - **New evidence**: the board tests something the paper lacks, such as a run on real robots by a third party. Two checks: our system fits as it is, and the run ends before the paper's deadline. If the row is public under the user's name during double-blind review, do not leave the score out on your own: say in one line that a reviewer could match the two, and let the user decide (user 2026-12-23, told of that risk:「b,为啥不放 正文.」). Decide to include it before seeing the score, and report it whatever it is (`../shared-references/benchmarks.md` §1).
     When the board scores on its own server and takes several entries, control rows need no second run: cut them from the same one (the first draft, the first version that runs) and upload them too, under rules fixed before any of their scores is seen.
   - **After the paper is public**: the board asks for released code or a paper, or publishes what gives the method away.
   - **No**: a poor fit.

   The paper gives the score, the board and the date it was read, not our rank, which moves. A double-blind submission does not name, link or rank our own entry.

7. **Report.** Lead with the one to do first and why, and recommend against a board in this first report (no entry, no message, no test run) when we would land near the bottom, our score on its public items is far below its rows, or the fit is poor. Then one table, sorted by route: can submit ourselves, by pull request or email, cannot submit. Columns: board, what it tests, route, whether an entry can be updated, whether the score can go into the paper (step 6), our rank out of how many rows (or "not measured" and the nearest rows), main catch. Give the date the rows were read and link each route's source. Boards that cannot be submitted to get one line together, so nobody looks them up again.
   - Say what a first submission takes: number of items, what has to be adapted, and cost taken from a run the project has timed, or "not measured".
   - In the same turn, without asking, write the boards found, their routes and our verdict into the project's benchmark notes, and correct any note the sources contradict. A board the user picks also goes into the project's todo ledger, with its route and what it waits for (the user's word, a run, the paper), so that no dispatcher starts it early.

## Submit

1. **Now, or after the paper is public.** Two questions per board (user 2026-12-22「会暴露方法的就要等论文发了再交」「如果不能多次提交那就要论文发了再交」):
   - **Does the entry give the method away?** Count everything the board publishes or its maintainers receive, not only the form's text. If it does, submit after the paper is public.
   - **Can it be submitted again?** If a system gets one entry, submit after the paper is public, with the version the paper reports. "Not stated" counts as one entry until the maintainers say otherwise; put the question in the first message to them (step 4).

   A board that passes both can have an entry as soon as the user wants one, and a better result later. Waiting holds back only the submission: run the experiment now, under the board's own run rules, so that the same run can be submitted later.

2. **Build the files** with the board's own converter, from the run the paper reports. Fix the configuration on public or development items, then submit the full set once; do not tune on the scores the board returns.
   - Every item ran and none was dropped; averages recomputed from the files equal the ones we report.
   - Hand over only what the board asks for. Our own hand-in and score files often carry the model's reasoning, host names, and run directories named after the method: extract the final answers into new files, and read program comments, file headers and media metadata too.
   - Scan the folder before it is zipped or uploaded, a gist included. A hit prints the matched text; public names go in `--allow`, and the output is never filtered:
     `python3 "${ARIS_REPO:-$(cat ~/.aris/repo)}/tools/privacy_check.py" --tree <dir> --leak '<run names|hardware|words that describe the method>' --allow '<public names>'`

3. **Write the public text**, modelled on the board's last accepted entry from an outsider. Answer only what the form asks, one phrase per field: no explanation, no closing paragraph (user 2026-12-22「以后你写的越少越好」).
   - **How the method works stays out** until the paper is public: give the model type and the base model, not the mechanism. Read each sentence, the one on data included, as a competitor would.
   - **The answer about training or in-domain data is strictly true.** Say whether any model was trained or tuned on the benchmark's data, whether its environment was used in development, and whether the board's own items chose the version. Compare item lists before saying a set was not used: two sets with different names can share the same scenes. Check every blanket "no" against the whole of development, not only training. When a shorter wording would be false, use the nearest true one and tell the user why.
   - **No venue, and nothing about a paper being under review.** Whether a signed entry is allowed during double-blind review is in the venue's own policy, not a guess: look in the project's notes first; if it is not there, read it once and write the clause and its link there.
   - **Entry name**: a short real word that sounds good and is tied to what the method does. Check it against the board's rows and issues and a web search for the field. If the entry shows an author or institution, a double-blind paper does not call its method by the same name: one search would lead a reviewer to the authors. Tell the user this when the name is chosen.

4. **A message to the maintainers.** While the paper is not public, first check the project's notes and the maintainers' recent papers and repositories: if they work on the same kind of method, send them neither message nor entry until it is, and report the board with that reason instead of asking (user 2026-12-23「不问了, 担心他 scoop 我」). Otherwise a message about the route can go out, without our score.

   It asks one or two questions: what decides whether we submit and their site, docs and repository do not answer. Say in one sentence what the system is, link the paper and code if they are public, say how many questions follow ("We have two questions:"), ask them, and close with a full sentence of thanks before the sign-off. Leave out what only matters after they say yes (who tunes what, the exact price), and anything about a second system. Read each question as the maintainer: if it needs our internal plans to make sense, cut it. Tell the user beside the draft why each question is there.

5. **Get the user's go-ahead on the exact text.** A row is usually permanent and under a name. Paste the whole text, not a summary of it, as plain text the user can copy: no blockquote (user 2026-12-22「你不要 引用不然不好复制」). With it give the entry name, the author or institution line, and the account that will post. The account shows on an issue or pull request and cannot be changed afterwards, so an anonymous entry needs an account the user controls that does not lead back to the authors; do not create one.

6. **Post.** If the user said they will post it themselves, stop here: give them the files' paths, the exact text for each field and the steps, and send nothing, not even an access request or a question to the maintainers. Otherwise check which account is active first (`gh api user --jq .login`). `gh` cannot attach files to an issue: put them in an unlisted gist or a public dataset, link it, then download a file and compare. Read the live text back.

7. **A posted text cannot be fully taken back.** After an edit on GitHub, anyone can still open the earlier versions from "edited", and watchers may already have the first one by email. `gh` has no call that removes a version; its author does it on the web page (edited → the version → Options → Delete revision from history). When something has to come out, edit at once, then give the user these steps and say what stays visible.

8. **Record it** in the project's benchmark notes: the board, the entry name, the link, the run it came from, where the files are, what the data question was answered, and whether it can be updated.
