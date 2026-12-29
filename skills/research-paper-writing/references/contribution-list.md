# The contribution list and the Abstract: who writes what

Read before touching a contribution list, an Abstract, their mirror in another
language, or a project's contribution page (`contribution.md` /
`contribution.html`).

## The rule

The authors write the contribution list and the Abstract, and their mirrors in
another language. An agent neither edits nor drafts them, unless the project's
paper `CLAUDE.md` has the session edit them
(`../../paper-polish/references/inputs.md`, Frozen spans). When the user gives
the text, the agent transcribes it word for word: text given in Chinese is
translated literally into English, with no `\S\ref` pointer added, no scope or
significance qualifier added, no sentences merged or reordered, and no items
evened out in length (user 2026-08-14, 2026-08-20). `SKILL.md` gives what happens when the authors
ask for a whole list by name (a Markdown draft beside the paper) or name one
sentence and the change (exactly that change).

Why: the contribution list and the Abstract price the paper; they decide how a
reviewer reads it. The agent's steady drift when drafting them is to rehearse a
whole results section in the contributions (cut class 7, cross-section
duplication), growing with every edit, and a small addition, a pointer or a
qualifier, changes the claim too. Like the project's other red lines (its
stopping criterion, for one), this stays the user's.

## When the agent does write

- **A claim that is not new is lowered or removed without asking**: *Claim only what
  is new*, below.
- **The user names it.** On 2026-11-02 the user commented in a Chinese draft
  「把我们的贡献写上去三点」, and the agent drafted three items from those the
  project's contribution page had settled. The next time, unnamed, it stays
  untouched. A forwarded external review that names Abstract and contribution
  items one by one, sent with「改改论文」, counts as naming (2026-11-16; the
  changes were reported, and the user answered「可以」). Change them per the
  review and list in the reply which items changed, so the user can take any
  back.
- **A new reading under an existing statement is added without asking** (user
  2026-12-01, on one project:「贡献列表, 加消融结果啥的直接 加好了 不用问我, 比如多一个底座,
  多一个 benchmark, xxx .」). In the contribution page, a new backbone's,
  benchmark's or ablation's reading added to an item's gain, to what is to be
  written with it, or to its scope goes in directly once its result page is
  closed; list the changed sentences in the reply and the commit. Each item's
  claim sentence (the bold one), what may not be said, and adding or removing an
  item stay the user's. Our reading of「补」: only a new reading under a statement
  already made. A reading against it (a new backbone where the method is not as
  accurate) is not an addition: report it first. The paper-figures preview page
  follows the contribution page, except that its cards have a length limit: there
  the reading goes into a float (`../../paper-readiness-page/SKILL.md` §4).
- **A qualifier a new reading forces is changed now and reviewed at the polish
  pass** (user 2026-12-12, asked whether to drop "significant" from an Abstract
  claim after an equal-budget rerun fell short of significance:「现在都不问，
  paper polish的时候统一问。」「现在都你自己定」). When a closed result page makes an
  Abstract or contribution sentence overstate (a "significant" the fair
  comparison no longer supports, a scope wider than the readings), the agent
  makes the smallest change the evidence supports, in the Abstract, the
  contribution items and their copies in one edit, instead of asking. It records
  each change on the ledger line of the work that forced it as
  `【polish 时过】<where>: <old> → <new>, <reason>`, and the polish report puts them
  all before the user at once (`../../paper-polish/references/report.md`). This
  is the one exception to keeping the claim sentence and its significance word
  for word; adding or removing an item and drafting new text stay the user's.
  In a project whose paper `CLAUDE.md` has the session edit these parts itself
  (`../../paper-polish/references/inputs.md`, Frozen spans), nothing is marked or
  held for the polish: change it, and give old → new in the reply and the commit.
- **The paper-wide hard rules apply here too** (user 2026-11-03「也要改」): the
  subject rule (a result sentence's subject is ours, not a baseline, a control
  recipe or a benchmark: `../../paper-prose-tighten/references/rulings.md` §6)
  and deleting unclear sentences are applied in the Abstract and the
  contribution items as well, not skipped and reported as "the user's". The
  claim and its significance stay word for word, with no pointer and no
  qualifier added; the copies in the body and in the Chinese draft change in the
  same edit.
- **The user names a change of structure: make it, keep the claims** (user
  2026-09-06). `itemize`, drop
  First/Second/Third, give each item a short title that alone is bold, and add
  the improvements from the source-of-record table (a range or the two
  endpoints, never a series, computed on the spot from the table in the clone).
  The co-author's sentences stay word for word, and the `%` comments holding old
  wording stay in place. The test is that the user named this paragraph and
  said how; a sweeping rewrite still lists the contribution paragraph as out of
  scope.

## Claim only what is new

User ruling 2026-12-25, on a contribution item that sold three properties prior
work already had:「这些主张 有 novelty 吗, 没 novelty 的干脆少主张一点」. It covers every
place that sells the method: title, Abstract, the Introduction's proposal
sentence, contribution items, the Advantages paragraph, Conclusion, and the bold
first sentence of the method figure's caption.

1. **Split the claim into properties and check each one alone** ("no training",
   "one call per round", "no second model", "works across domains"). For each,
   name the nearest paper that has it, in that paper's own words. Start from the
   project's novelty pages and the papers its Related Work already cites, which
   may have the property without our text saying so. A property no page has
   searched is searched before it is claimed.
2. **Write it by what the check found.**

   | found | where it goes |
   |---|---|
   | no earlier paper has it | may be an item, at the strength the evidence allows |
   | an earlier paper has it | described once in the Method, credited in Related Work; not in any place listed above as ours |
   | only the combination, or a wider scope, is new | one plain sentence that credits the base and states the scope: "Building on X, we run one procedure on N domains" |

   Several known properties side by side do not make any of them new.
3. **A property our own ablation does not favor is not sold either**, new or not.
4. **Results need no novelty.** A gain over other people's methods under a fair
   protocol stays, worded by its test.
5. **Do not write "this is not new" in the paper.** Drop the selling words, keep
   the description, and give the credit where the prior work is introduced.
6. **If no item keeps a new method step, tell the user so**, and name the nearest
   candidate that has a novelty verdict and a reading. Do not stretch a
   difference to fill the gap.

Lowering or removing such a claim is done directly, in every copy at once
(`../../shared-references/claim-copies-sweep.md`), and the reply lists what
changed. Adding a claim stays the authors'.

## A claim that rests on one benchmark

User ruling 2026-12-27:「只靠一个 benchmark的主张 ，要么补一个，要么挪进附录」. It covers
the places *Claim only what is new* lists. Adding "on Benchmark A" to the sentence
and leaving it there is not a third option.

1. **Count benchmarks, not runs.** More seeds, batches, judges, baselines or
   agents on one benchmark, or a held-out split of it, are still one benchmark,
   even when every batch passes the test. A benchmark where the same comparison
   was run and no gain was detected does not count as the second one.
2. **Add one**: choose it by `../../shared-references/benchmarks.md`, and set the
   day it must have been read, counted back from the abstract deadline. What was
   already tried is listed with the claim, so that nothing is run twice.
3. **Otherwise move it to the appendix**, when that day passes or when no
   benchmark is left worth trying. The claim leaves every selling place at once
   (`../../shared-references/claim-copies-sweep.md`), the overview figure
   included; its tables and paragraphs go to the appendix, and one sentence in the
   Experiments points there. The reply lists old → new.
4. **A baseline that exists on one benchmark only** (the benchmark's own
   monitor, say): the claim switches to a comparison that was run on several
   benchmarks, and the one-benchmark comparison stays in the results section
   (user 2026-12-27).

A reading on one benchmark that supports a claim made on several stays in the
body: the rule is about the claim, not about each table.

## What an item says

Titles, the method item and independent items:
`../../shared-references/manuscript-craft.md` §2, Introduction. Structure (user
2026-09-21, 2026-11-15):

- The Introduction always ends with the list, and the list states the Abstract's
  claims at the Abstract's strength. Modules of one method share one item; an
  analysis finding or a resource gets its own.
- Each item states a technical contribution, with no numbers, no result sentence
  and no benchmark name (`on unseen tasks`, `without the extra module`). A "we
  find X helps" finding the user set as an item of its own stays one, not folded
  into the last item (user 2026-10-26, on one paper).
- The experimental improvements merge into one short last item, titled with the
  improvement (`Consistent gains in all N settings`, N counting what the item
  lists), one or two memorable numbers per setting, each comparison stated once
  (`on <Benchmark> (<ours>\% against <baseline>\%)`); the fine-grained numbers
  stay in the results. Numbers and benchmark names appear in the last item only.
- After the method, the Introduction has a paragraph of prose on how the method
  performs (the headline, generalization). No sentence and no result sits both
  there and in an item, or in two items.
- The list introduces no name: each benchmark, split, coined term or variant name
  in it appears in the Introduction's prose above.

Checks on `<intro file>`:

- `awk '/begin\{itemize\}/,/end\{itemize\}/' <intro file> | grep -nE 'Unlike|In contrast|Prior work|Previous work|Existing (work|methods)'`:
  each hit is a lead-in to delete, unless it is the one contrast readers would
  otherwise confuse.
- Read each `\item` but the last for benchmark names. List the capitalized and
  hyphenated names inside the `itemize` and `grep -n` each: a first hit inside
  the list breaks the no-new-name rule.

No recipe details (user 2026-11-03「贡献不要讲细节 每个batch一半换」): data mixes,
inclusion criteria, how the ablations compare, and item-by-item differences
from one prior paper belong to the Method and Experiments; an item keeps what
the method is, what was found, and (last item) the improvement. Before
deleting, grep the body to confirm the claim is still stated there.

No prior work first (user 2026-11-16): `../../shared-references/manuscript-craft.md`
§2, Introduction. The project's contribution page still records what is new
against others; that serves Related Work and novelty checks, and is not written
into the items.

## The project's contribution page

- **It holds contributions only** (user 2026-10-28「以后只有具体贡献是我写」). The
  user writes the concrete contributions; the agent updates the supporting
  readings and the bounds. Method details, configurations and settings ("X is
  the default") do not go there (e.g. "rewrite-on-demand is the default plan
  prompt of the full system"); they belong to result pages and memory. A reading
  carries no method qualifier such as a prompt version: to qualify it, cite the
  result page.
- **No details** (user 2026-10-29「contribution 细节还是太多了所以经常过时」「不该写这种细节」).
  What each item can and cannot claim is one sentence of conclusion plus the
  result page's name: no issue numbers, table numbers, recipe parameters (steps,
  thresholds, lookahead, positive ratio, passes), protocol details, episode or
  task counts, which recipe was or was not trained or evaluated, or whether
  this round stopped. Those belong to the result pages and the idea page, and
  written here they go stale the moment an experiment closes. Not to write: "the
  recipe that computes the advantage with a value function at the same number of
  positive passes was neither trained nor evaluated".

## How to apply

- Sweeps such as `paper-prose-tighten` list the contribution paragraph and the
  Abstract as out of scope and report "untouched", while those are frozen
  (`../../paper-polish/references/inputs.md`, Frozen spans).
- Other prose (method, results, supporting sections) and the docs (to-do list,
  result pages) are edited directly as usual.
- After deleting something from the contribution paragraph, check whether a
  `\ref` it alone cited is now an orphan
  (`../../shared-references/claim-copies-sweep.md`).
- Text a co-author edited by hand anywhere else: `paper-prose-tighten`, Hard
  stops.
