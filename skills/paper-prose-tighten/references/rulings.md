# paper-prose-tighten: the user's prose rulings no cut class carries

Read this before writing or editing a paper's result sentences, its wording of a
null, its word choice, the Introduction's critique of prior work, or a comparison
paragraph; and whenever a project's paper rule file points here. Each entry is a
user ruling with its date: do not relitigate it, cite the date if asked to reverse
it. A project's own paper `CLAUDE.md` wins where it says otherwise.

An agent's drafts drift one way, toward growth, and every added sentence stands
up on its own: each number checked gets printed, each objection thought of gets
answered first, each conclusion is restated in the Introduction. The rulings
below answer that drift. The red line common to all of them: deleting words
never upgrades a claim (`SKILL.md`, Hard stops).

## 1. Result sentences and nulls

How many result numbers a sentence carries: `paper-table-craft`, *Result
numbers in the prose*. The contribution list's last item carries the
improvement: `../../research-paper-writing/references/contribution-list.md`.

**A percentage-point difference written `\%` is not an error** (user 2026-09-23
「写 % 不管」). Do not change it and do not report it: skip an audit item that
flags %→pp, never put one on a list for the author, and leave a sentence the
author changed to pp as pp.

**A cell whose interval includes zero**

- By default it is not named: delete the whole clause. Do not label it
  `undetermined` / `directional` / `inconclusive`, and do not upgrade it the
  other way to `no difference` / `unaffected` / `flat` / `equivalent`
  (equivalence needs a pre-set equivalence bound and a TOST) / `do not pay`.
  Judge a word by what it says, not by its form: the size of a difference, or
  whether there is an effect.
- `not significant` / `undetected` / `no detectable` / `no detected` only where
  "no difference was detected" itself carries weight (typically: why an
  inconsistency in the design is harmless); the preferred wording is `does not
  yield a statistically detectable difference`. Carrying no weight, it is
  filler: delete it. (User 2026-09-25「CI 含 0 只能说明没有检测到显著差异」,
  relaxing 2026-08-26「undetected gone as well , 记住」.)
- **Ours is higher and the test does not resolve it: write `outperforms`,
  without `significantly`** (user 2026-11-16「没事, 你就写更好, 不写显著.」;
  general the same day,「是这样的」; for every paper, 2026-11-20). `lies above`
  is retired paper-wide (user 2026-11-16「统一为outperforms」): every higher
  value that was not resolved or not tested is `outperforms`, and the paper's
  statistics paragraph defines the words that way. The values sit in a table.
  The result page still records the comparison as not resolved, and
  `significantly` stays reserved for resolved comparisons. The contribution list
  and the Abstract are not edited for this.
- **Reverse exception: a baseline's printed value is above ours and the
  difference is not significant → say so** (user 2026-09-09「置信区间含 0 不显著.
  interval 不知道是不是置信区间, 不显著要说出来」), in full, `not significant`
  plus `confidence interval` (never `interval` alone): `the paired difference
  runs both ways and is not significant on either backbone: its 95\%
  confidence interval includes zero`. A sweep does not delete these sentences.
  It covers only non-significant cells: a baseline significantly above ours
  gets no added sentence (user 2026-11-01「哪来的规矩， 不用说。」, after an agent
  stretched the exception into "say so whenever a baseline is higher" and added
  one for an appendix table).
- A paper may fix its own wording. One did (user 2026-11-16「不显著的句子就不要讲了」;
  on 2026-11-18 the reverse exception still held there,「我记得我说过一句话, 如果
  低 但是不显著 要讲」, reading A of two; the same day「低于就不要说, 也不要说数字把」):
  captions carry no sentence about non-significance, and the prose says only
  that the difference is not significant, naming neither the lower side nor the
  numbers: `\method does not differ significantly from X on A and B`. An
  earlier record that 11-16 also dropped the baseline-higher cells was the
  recorder's own extension.
- **One or two cells slightly lower and not significant do not narrow a claim**
  (user 2026-11-06「不改, 审稿人是扯淡啊, 不要这种建议. 有一两个低一点不显著的完全不影响结论」).
  A claim that holds on most benchmarks is written as is: not scoped benchmark
  by benchmark, not deleted. A reviewer who asks to limit its scope on such a
  cell is wrong: no to-do for the author, no replacement sentence, and in a
  review triage it goes in the "no change" group in one line. A reviewer who
  picks cells out of a table: `../../shared-references/reviewer-personas.md` §4,
  case 4 (user 2026-11-22).
- **Order of the fix** (user 2026-08-26「为啥不直接删了呢」): ① Is the sentence a
  restatement (the appendix or a figure carries the same measurement)? Delete
  the whole sentence, then check whether the deleted half was one pole of a
  comparison and whether its `\ref` is still cited elsewhere. ② It is the only
  carrier of the measurement: state how small the point estimate is with a
  magnitude word (`barely moves` / `slightly` / `exactly level`). Do not delete
  the ablation: for many ablations that null is the whole result, and cutting the
  clause cuts the ablation and breaks the cross-references that point at it.
  ③ Before writing the magnitude word, check the point estimate: if it is of the
  same order as a cell already judged significant, `barely` is not allowed,
  still less `costs slightly` read off the sign. Write nothing.
- Self-check: count each fixed string separately with `command grep -ric` (in
  Claude Code `grep` is ugrep with `--ignore-files`, and `-r` silently skips
  gitignored files). A resolved phrase (`neither interval covering zero`) is
  not a hit.

An edit the author asks for in a table leaves the prose alone:
`paper-table-craft`, Rulings (2026-11-15).

## 2. Short by default (user 2026-08-01「以后不要每次都弄太长」)

For writing and editing alike: before adding a paragraph, an appendix section or
a table, ask whether leaving it out would change a reviewer's decision; if not,
leave it out. A length check ranks by yield: ① orphans (scan `\ref` across the
paper; an appendix section, figure or table the main text never cites is
deleted, within the hard stops); ② caveats and self-defence paragraphs;
③ restatement (the Introduction's contributions rehearsing the results, one
thing told in the body and again in the appendix). Its report gives a page
estimate and risk tiers (moves no claim / needs the author's ruling), and lists
"move to the appendix" apart from "delete": it never merges the two decisions
itself.

## 3. Words and sentences (user 2026-08-24, from an external review and an audit)

- The test is whether the reader holds a definition, not whether the word feels
  natural to us. Words of the working ledger (calling a benchmark a "court")
  stay off the page; two names for one thing become one; a word with several
  senses in the paper keeps one, the others are replaced.
- A word a reader stalls on: delete, then reuse, then define, in that order; a
  noun used once is deleted by default (user 2026-08-26「the gate 就应该删掉 而不是定义」).
  The procedure is `paper-jargon-pass`, pass 2.
- A ledger noun phrase that cannot be said clearly (`The two marginals are exact
  quotas`) is unpacked into sentences in plain words, not given a definition
  (user 2026-08-27「都太奇怪了,你改写的用简单词,就好理解」).
- `arm` is banned paper-wide (user 2026-09-22, overturning an earlier "its sense
  is stable, keep it"). By context: `variant` / `configuration` / `condition` /
  `setting` / the control's own name; generically `baseline`, never
  `comparator`. Never a replace-all.
- `budget` is banned paper-wide (user 2026-09-10): capacity → `context`, count →
  `count`, upper bound → `cap` (an external system's: `limit`).
- `baseline` in several senses (base model, comparison model, a control
  condition) is fine (user 2026-09-24「这里没问题」); it is not a collision to
  unify.
- Code keys, data keys, `\label`s and artifact paths are not page text and stay:
  changing one breaks a read from the source of record or a reproduction anchor,
  and no reader sees any of them. A caption word written by a generator is
  changed in the generator.
- Judge by `grep -own '\<word\>'` over the whole paper, every hit read back, not
  by feel.
- **Sentence length and dashes.** A sentence of 45 words or more is split. `---`
  is banned in prose paper-wide (user 2026-09-10, replacing "at most one pair
  per sentence"); it passes at zero hits of `grep -n -- '---'` over the section
  files. To split: an aside becomes a comma pair or parentheses, what follows a
  colon becomes its own sentence, a semicolon becomes a full stop, an aside
  moves forward. The claim stays word for word (changing a claim is the
  Escalation, `one-test.md`). A sentence defining symbols, one listing
  citations and a three-part parallel list are not split.

## 4. A published number the paper calls incomparable is no win (user 2026-08-24, from an audit)

Once the paper argues that a kind of comparison is not comparable (a same-base
number published on another implementation stack, say), it never writes "ours
beats that number" elsewhere: incomparable when it is unfavourable and cited when
it is favourable is what a reviewer catches first. Printing the published number
as background, or saying that a difference comes from the stack, is disclosure
and stays. Such a win also hides outside the prose: a table's bold (a max taken
over a row that includes the published cell) and a published reference line in a
figure, so grep more than `.tex`. Magnitude check: a cross-stack margin inside
the paper's own recorded range of pure stack difference is already explained
away by the paper's own argument. A result showing the advantage narrowing stays:
deleting it leaves only the favourable cells, the same selective citing.

## 5. A sentence whose source cannot be found is deleted (user 2026-08-27)

A blind read meets a quantity it cannot place: look for its source in the code
and the artifacts. None → delete the sentence, and do not put it on a list for
the author to rule on: that hands the burden of proof over, and these sentences
are nearly always early-draft leftovers. Found, with values that check out → it
stays, however vaguely worded. The test is "searched, no source", not "reads
like filler".

## 6. The subject of a result sentence is the method (user 2026-09-21「永远不要说 baseline 如何如何 ... 永远要说 \method or our method 如何如何」; the same day for benchmarks,「主语也不应该是数据集」)

- The assertion hangs on `\method` / our method, never "the baseline does X".
  The test is not whether a baseline is named (naming what we compare against is
  required) but **who is the agent of the verb**.
- In order: ① switch the subject and restate the same numbers ("the control
  recovers none of X" = "ours keeps all of X"); ② delete a clause about the
  control's absolute position (`ends at most slightly above the official recipe`,
  `collapses on the last bucket`): that is the table's and the figure's job, and
  the cut removes an observation in our favour, upgrading nothing; ③ if the main
  clause cannot stand after that, rewrite it as where our lead is (`the baseline
  collapses on X while \method climbs` → `\method climbs across the axis and
  pulls furthest ahead on X`).
- Switching the subject means re-checking the point estimates: quantifiers
  change sides (the control `recovers none of the gain` = ours `holds all of its
  lead`), and "where the lead is largest" is computed condition by condition
  before it is written; it may differ by benchmark. Read the numbers back from
  the compiled figure with `pdftotext -layout`, never from a sentence in a
  generator's docstring.
- Not violations: a sentence defining or identifying the control; a relative
  clause that uses the control to scope a subset (`the questions the baseline
  cannot encode`); a protocol disclosure (why a same-stack baseline is needed);
  Related Work saying what prior work did.
- A benchmark is not the subject either: accuracy is not a property of a
  benchmark but `\method`'s reading on it. The benchmark becomes an adverbial
  (`on <Bench>, \method leads`) or a modifier; the dative counts too (`costs
  <Bench> 3.58 points`); a statement about prior work goes passive (`the pattern
  predicted by the benchmark's own ablation`). Not violations: a benchmark's
  identity sentence, its own properties or publication facts (`<Bench> publishes
  no input recipe`), protocol and denominator disclosure, a figure's panel
  description.
- Self-check: grep each control's and benchmark's name next to the verbs
  `collapses|falls|drops|fails|cannot|does not|leaves|ends|sits|loses|leads|narrows|keeps`
  and judge the agent sentence by sentence; sweep the copies in generators and
  figure assets with the rest (`../../shared-references/claim-copies-sweep.md`).

## 7. Fewer enumerations (user 2026-11-16「不要枚举, 记住, 论文枚举越少越好」)

Every list on the page (methods compared, benchmarks, settings, variants) first
asks whether one class name does the work. If it does, use the class name and
let the table list the members: `outperforms <variant A>, as well as
<variant B>` → `outperforms … the alternatives to <the core component>`. The
class name has to hold for every member; with `significantly`, check member by
member that each was resolved, and never let a class name upgrade a claim. The
line against cut class 10: class 10 removes one quantity's string of values,
this ruling governs lists of names. The contribution list and Abstract are still
the user's, and are not changed for this.

## 8. The Introduction: prior work's shortcomings and their sources (user 2026-11-15)

- **List only the shortcomings we solved** (「要保留我们解决了的, 我们也解决不了的不能写.」).
  Each shortcoming the Introduction lists for prior systems is backed by a
  result where our method is *significantly* better than the control on the same
  kind of benchmark. A shortcoming where we are only slightly higher, not
  significant, lower, or untested is not written, however good its source.
  Check each against the result pages (per-dimension tables included) before
  writing.
- **Cite works on the same kind of system as ours** (「赛车和我们有个锤子, 不引」).
  A source for an Introduction claim comes from our own field (for a robot
  manipulation paper: manipulation and embodied agents). A work on an unrelated
  platform (1:10 racing cars, 6G edge computing, pure networking systems) is not
  cited, however well its sentence fits. With no close source, delete that half
  sentence, or say only what close works already in the bibliography support.

## 9. A win is "better", not "lower" (user 2026-11-17)

User: 「三个考场上 <method> 的合计都显著更低，不好听啊, 记住, 都应该说更优」, on the
conclusion sentence of a same-hardware time comparison in a second-round
rebuttal reply. For a smaller-is-better quantity (time, memory, tokens), when
ours is smaller the conclusion says `better` / `significantly better` (更优 /
显著更优), not `lower`; the numbers are still given, and the reader sees the
direction. The same round:「「只问一道题时 <method> 的合计中位数更高」 不写」: a reply
carries no stand-alone sentence saying we are worse. The sentence kept says
from where we are better ("better from the fourth question on"); the table
still gives every number. Our reading, not the user's words: deleting the
disadvantage sentence never licenses rewriting the remaining one to claim an
advantage in that condition.

## 10. Comparison with prior methods

- A `Relation to prior …` paragraph (user 2026-08-28) opens on our advantage,
  enumerated `First, … Second, …`. It does not open on a mechanism frame (`X is
  the shared skeleton … the differences sit in …`); the detailed comparison
  comes after the advantages.
- Related Work does not discuss our method (a co-author's note of 2026-09-21,
  forwarded by the user: 「people rarely read related works carefully. no need to
  discuss our method in related works. if want to highlight our advantages,
  better to write it in section part like sec 3.5」「if need more space due to
  page limit, can make the related work shorter」). Two paragraphs, each may end
  on the gap the prior work shares, never followed by `\method … instead`;
  advantages go in the method's Advantages paragraph (one `\paragraph`). Over
  the page limit, Related Work is the first cut: no citation is deleted, the side
  remarks unrelated to the claim go (a protocol the experiments already gave, a
  contrast of modalities). Rule and procedure:
  `../../shared-references/manuscript-craft.md` (Background / Related Work) and
  cut class 11.

## 11. A cross-reference names the float, not where it lives (user 2026-09-21「`(Table 7, Appendix B.5)` 不要有, `Table 7` 就够了不需要进一步指出在哪里」)

`Table~\ref{tab:x}`, `Figure~\ref{}` and `Algorithm~\ref{}` locate themselves:
the reader clicks. `(Table~\ref{tab:x}, Appendix~\ref{app:y})`,
`Table~\ref{tab:x} (Appendix~\ref{app:y})` and `Table~\ref{tab:x} of
Appendix~\ref{app:y}` all become `Table~\ref{tab:x}`. A stand-alone appendix
pointer to an argument, not to a float, stays (`Appendix~\ref{app:y} repeats the
split …`). An appendix label left with no reference needs nothing (LaTeX does
not warn, and the table sits in that section). Self-check, zero hits:

```bash
grep -rn -E '\\ref\{(tab|fig|alg)[^}]*\}[^.]{0,25}(Appendix|App\.)~?\\ref' <section dir>/
```
