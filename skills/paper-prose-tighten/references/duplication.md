# paper-prose-tighten: classes 7 and 13 (the same content or comparison stated more than once)

Read this when you hold a class 7 or class 13 candidate and are about to cut or merge it, and before any pass
over whole sections or a whole paper. Class 13's copy check needs the intro, conclusion and abstract, so it
is the owner's; an editor handed lines reports a copy that disagrees.

### 7. Cross-section duplication (跨节重复)

Two paragraphs in different sections carrying the same content at different
resolutions. Individually each reads fine; the duplication is only visible from
the paragraph map (`procedure.md` step 1), never from reading straight through — by
the time the reader reaches the second copy, the first is 8 pages back and the
author has forgotten writing it.

The recurring shapes, in descending yield:

| Shape | Fix |
|-------|-----|
| An intro **contribution bullet that pre-plays a whole results subsection** — the same sensitivity grid, the same axes, the same per-benchmark ordering | Do not edit: the authors write the contribution list (class 13, last row). Report the overlap and what the bullet could drop. |
| A finding stated in a results **subsection** and again as a **conclusion/analysis bullet** | Keep the results copy; delete the bullet — unless the bullet carries something the subsection does not (see the duplicate hard stop, `hard-stops.md`). |
| The method's governing **principle** stated informally in the intro and formally in the method | Intro keeps the hazard in one sentence and cites `\S`; the formal statement, the decomposition, and the concrete quotas live once, in the method. |
| A **scaling / cost / budget** argument in the intro and again in a "Bounded X" method subsection | Same rule: the intro asserts the property, the method derives it. |
| The **motivation** ("full-resolution images are too large to fit") in the intro and again in Settings | Settings keeps only what scopes the *experiment* (which benchmarks exceed the memory limit). |

**Rewrite pattern:** decide which section is the fact's semantic owner —
normally the one that *derives* rather than *asserts* it — and reduce every
other copy to a claim plus a `\S\ref{}`. This is SSOT applied to prose.

**Keep** the second copy when the two are at genuinely different resolutions and
the reader needs both: an intro one-liner and a method derivation are not
duplicates. The test is whether the second copy contains a *number, a
comparison, or a mechanism* the first does not.

### 13. One comparison split across sentences, and copies that disagree (同一个比较说好几遍、各处副本对不上)

The same verb against the same baseline, repeated sentence after sentence, each
time with one or two new conditions. This happens when results are added one at
a time as runs finish: each new benchmark gets its own sentence with an `also`.
Class 4 misses it because each sentence states a different fact. Class 12 misses
it because each sentence is short.

| Cut | Write |
|-----|-------|
| `Our method significantly outperforms the drafter alone on Bench-1 and on Bench-2, …` / `On Bench-3 our method also significantly outperforms the drafter alone.` / `Our method also significantly outperforms the drafter alone on Bench-4, and outperforms it on Bench-6.` | `Our method significantly outperforms the drafter alone on Bench-1, Bench-2, Bench-3 and Bench-4, and outperforms it on Bench-6 (Table~\ref{tab:main}).` |
| `on Bench-1, on Bench-2, on Bench-4 and on Bench-5` | `on Bench-1, Bench-2, Bench-4 and Bench-5` (the same repetition at word scale) |

**Rewrite pattern:** write one sentence per baseline. The significant conditions
go in one list. Point-estimate leads (`outperforms`, without `significantly`) follow as a second clause
with `it`, so the baseline is named once. A scope that holds for only some
conditions (the held-out 40 repositories on two of the benchmarks) becomes its own
short sentence after the list; do not nest it inside the list. A different table
is no reason to keep a separate sentence: cite both tables. After merging,
re-read every later `both benchmarks`, `either`, `there` in the paragraph,
because the merge changes what they refer to.

**Keep separate:** a different baseline, or a different metric (success rate
against successes with every line from the drafter). A different metric is a
different claim, even when the verb is the same.

**The inventory doubles as the copy check.** A comparison stated in Results
usually has copies in the intro, the method's advantages, the conclusion and the
abstract. A result added later tends to reach one copy and miss the others. For
each baseline, list every sentence in the paper that compares against it
(`procedure.md` step 3): section, verb (`significantly outperforms` / `outperforms` /
`completes significantly more tasks with every line its own`), metric, and
conditions. The Results sentence owns the claim. Every copy is a derived form
(SSOT), so a copy that disagrees with Results is a bug in the copy. Fixing it
does not change what the paper claims. Copies outside the prose (figure text,
generator strings, data files, appendix pointers) are swept per
`../../shared-references/claim-copies-sweep.md`.

| Mismatch | Fix |
|----------|-----|
| A copy lists fewer conditions than Results (the conclusion omits Bench-3) | Add the missing ones to the copy. A copy that enumerates must enumerate all of them, or use a summary word that is true for all |
| A copy's verb or metric is stronger than the one in Results (`significantly outperforms` where Results has significance only on every-line-own completions) | Weaken the copy to the Results wording |
| A copy states a condition Results never states (`outperforms it on Bench-7` in the intro and conclusion only) | If the table shows it at the copy's strength (a point-estimate `outperforms` only needs the table), add it to Results. A significance claim with no Results owner goes to `/paper-claim-audit`, not into Results |
| The mismatch is in the abstract or contribution list | Do not edit: the authors write those. Report it |

**Ruling (user 2026-11-03).** 「这重复也太多了 … 明明可以就说一次 <base policy>
单跑」; the copy check answers 「补进结论, 这只是个例子, paper prose tighten
能发现这种错误吗?」.
