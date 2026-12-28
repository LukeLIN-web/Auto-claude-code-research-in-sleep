# Benchmarks

The rules on which benchmarks a project runs, which rows go on each, how other
papers' numbers are used, and when a benchmark leaves the paper. Scoring
integrity (official code, unmodified, on the planned split) is
`experiment-integrity.md` §5. Prose about benchmarks (one verdict per group,
none named in the conclusion, never the subject of a result sentence) is
`manuscript-craft.md` and `paper-prose-tighten`; table layout is
`paper-table-craft`.

## 1. The set

- Existing public benchmarks, at least two. The harder the scoring the better:
  ground truth, a scoring program or a simulator verdict before a model judge.
- The set may grow or change as understanding of the benchmarks improves
  (whether the scorer overlaps the checks in the loop, whether the ground truth
  is exposed, whether it runs locally). Each addition or switch is decided
  before the method's numbers on it are seen, logged with date and reason.
  Baseline numbers, such as single-shot generation, may be looked at first: they
  reveal nothing about the method.
- Every benchmark that was run is reported, except as §4 allows.
- Before adding a benchmark to compare with other papers' numbers, read what is
  free first: our base model's single-shot row on it, and the ground truth
  scored against itself. A single-shot row that already beats every paper row
  and sits within the measurement floor means the benchmark cannot show the
  method (§3, §4).

## 2. Which baselines run on which benchmark

A baseline runs on every benchmark it applies to, not on every benchmark. For a
method built on a base model (an agent loop, a harness, a prompting scheme), the
baselines rerun on our base model come in four kinds, each with its own reach
(user 2026-12-12, after reading how published harness papers do it):

1. *The same base model without the method* (one generation, no loop): every
   benchmark our row is on. A column with our row and without this one compares
   us only with numbers other papers report under their own protocols, so fill
   it (「要补」).
2. *The harness a benchmark ships* (its own refinement loop or reference agent):
   that benchmark only.
3. *Prior methods for the same task*: rerun on our base model with their own
   prompts and runner, not copied numbers. Run them on every benchmark of that
   task type, and do not port them to other task types.
4. *A general coding agent or CLI* on our base model with its default
   configuration: usually the main benchmark. It applies everywhere, so a
   reviewer may ask for it on any column.

Every baseline lands on every benchmark only when all benchmarks share one task
type. Match the budget (calls, attempts, tokens per call) between our row and
each rerun baseline, and state it.

**A baseline set up differently from our row is a mistake to rerun; one set up the
same is not tuned again** (user 2026-12-26). Before launching a baseline, check
the model settings item by item against our row: thinking on or off, the reply
cap. Where the released code does not say, do not pick a value; report the
mismatch to the user. Rerunning a baseline whose setting we chose wrongly is
fixing our error. Once the settings match, do not change them to move its score.

**A sentence does not need every benchmark** (user 2026-12-25: 「没必要对于每句话
所有 benchmark 都跑, 尤其是这种 … 符合直觉的论点」, 「3 个 benchmark 就够了」).
The four kinds above fill the main tables. A sentence about why the method works
or which component matters (the loop with a component beats the loop without it)
is settled once it is significant on three benchmarks, most of all when readers
already expect it.
- Do not run, re-score or propose anything whose only outcome is one more
  benchmark or base model under such a sentence, and do not ask the user about it.
- The abstract, the introduction and the contribution list give the count ("on
  three benchmarks") and name none; the table and the experiments section name
  them.
- The count is the benchmarks where it is significant. One that was run and came
  out otherwise is still reported (§1).

## 3. Other papers' numbers

- **Getting a published method's score without running its code** (user
  2026-12-11: 「尽量少自己跑, 能抄分数的直接抄」, then 「那我们去它们的
  benchmark 上跑我们的方法啊. 这样是可以的, 我的意思是不跑他们的代码.」), in
  this order:
  1. the score its paper prints on our benchmark and metric, side by side;
  2. where our benchmark holds the same items as one theirs was scored on, score
     the outputs we already have under their metric, with no new generation, and
     copy theirs beside it;
  3. otherwise run our method on a benchmark where their paper reports, under
     that paper's protocol and scorer, and copy their rows there. Prefer a
     benchmark where several of the nearest methods report, and a backbone their
     table already has.
- **Paper rows sit in a row group of their own.** They follow their own
  protocols and base models; they are placed beside ours and not tested.
- **A cross-protocol claim says nothing about the method when our single-shot
  row also makes it.** Before writing that our row is above every leaderboard
  entry or above a paper's printed row, check whether our base model's
  single-shot row already clears it. If it does, the comparison measures base
  model and protocol: delete the sentence and keep the paper rows in the table
  (user 2026-12-13: 「1. 删」).
- **A comparison is aligned only when both rows share base model, environment,
  protocol and call budget** (user 2026-12-13: 「对齐的加到todo， 更新idea2todo
  以后要对齐」). This holds for a sentence and for a derived column (a relative
  improvement, a rank) that sets our row against another. A paper row run in its
  authors' environment, a baseline on another base model, a one-call row beside
  our multi-call row, and an improvement computed against a baseline another
  paper printed are not aligned.
- **Before building a published method's row on our base model, run its own
  parser on our base model's real answers.** Its prompts ask for a format its
  code parses (a fenced JSON block, a tool call). A dry run against a stub
  server writes that format, so it cannot show whether our base model follows
  it. Send ten or so calls with the method's own prompts to a server of our base
  model that is already up, and count the answers its parser accepts. When many
  fail, the row cannot measure the method as published: put relaxing the parser
  or dropping the row to the user before the design page and before claiming a
  card.

## 4. Leaving a benchmark out of the paper

A benchmark may be left out, even after its numbers are seen, in two cases:

- **Our method cannot be compared on it.** Its metric judges a state our method
  does not judge, or its score depends on models we cannot call (user 2026-12-07:
  「感觉确实比不了, 要不把这个表撤了.」).
- **It cannot rank the strongest rows** (user 2026-12-12: 「都刷满了」;
  2026-12-13: 「感觉这个 bench 很差啊, baseline weak, 也看不出方法有用」). That
  holds when either is true:
  - the rows on our base model (ours, the baselines run on it, and the base model
    alone without the method) all sit at the metric's ceiling, or within its
    measurement floor: what the ground truth scores against itself, or the
    metric's resampling noise;
  - the score is dominated by something the task input does not state
    (dimensions a text prompt leaves out), so no method given that input can
    move it.

  Published rows that the base model alone already beats rank only base model
  and protocol, so beating them is not separation (§3). The test is whether the
  table can rank the rows, never who leads.

When a benchmark leaves: the date and reason go in the process log, and its
numbers stay in the results record. Runs scheduled only to fill its cells are
shelved with it, since no outcome changes the paper. Its column leaves the
tables rather than staying with empty cells.
