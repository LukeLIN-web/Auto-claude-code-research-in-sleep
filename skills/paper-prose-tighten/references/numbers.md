# paper-prose-tighten: classes 1 and 10 (counts and value series in prose)

Read this when you hold a class 1 or class 10 candidate and are about to cut or rewrite it.

### 1. Bookkeeping enumerations

Internal-state counts, sub-slice denominators, and pair splits printed to show
the work was done.

| Cut | Why |
|-----|-----|
| `active channels $612 \to 597$, so blurring perturbs the mask without collapsing it` | the reader needs "the mask does not collapse", not the two integers |
| `an exact $64{:}64$ split of the discordant pairs` | the delta already said "tie" |
| `same-image discordant pairs $151{:}97$` | redundant with the reported delta and its interval |
| `A is mostly partial ($37$ of $60$), C complete ($170$ of $190$)` | three parenthetical fractions to support one qualitative sentence |
| `the small-object miss contributes 27 of the 33` | a count of a count |
| `label balance $1204/1203/1204$`, `$903$ each over the four classes` | already in the config table; prose repeats it |

**Rewrite pattern:** keep the *qualitative* fact, drop the arithmetic that
demonstrates it. "blurring perturbs the mask without collapsing it" is the whole
content of the first row.

Two more shapes the table above lacks:

- **Restating the full denominator**, number and phrase together: `all $877$ of
  its questions`, `full denominator`, `every question`, `at an identical
  denominator` (user: 「all $877$ of its questions 为啥不能全跑?」「为啥要枚举这些废话?」
  「本来就默认是全部没必要说来说去」). The full denominator is stated once, in the
  protocol section's "every denominator is the official full set"; elsewhere
  only against another denominator, or where the official protocol moves
  unanswered items out of it.
- **A stratum's or subset's n**: a paired interval already states the sample
  size, so printing n says it twice. Do not keep an n because it sits next to a
  null and seems to protect the claim; that is how this shape comes back most
  often.

The test: **is the number the claim itself?** `moves neither reported score` is
the claim, `$51.22 \to 51.19$` is scratch work; `Not one question flips` is the
claim, `$90{:}0$` is scratch work.

**Keep** a count when it *is* the finding: a denominator that scopes the claim
(`318 of 450 images exceed the native resolution`), a headline delta, an
interval, a rate the argument turns on (the coverage that decides whether a
baseline is fair). Two more keeps: the size of an artifact we built (the reader
has no other place to learn it; it is configuration, not bookkeeping), and an
`N of M` that is structure or configuration (`keep $3$ of up to $12$ blocks`).

**Rulings (user 2026-07-30, 2026-08-05; 2026-08-25「不允许出现这种,全部删掉」).**
The appendix is not exempt. The first ruling was one line with no example, no
grep and an exemption beside it ("the appendix may keep numbers"), and the
bookkeeping counts all grew back in the appendix: a rule written without an
example and a self-check, and offset by a neighbouring exemption, does not exist.

### 10. Value series across conditions (罗列)

One quantity's readings at three or more conditions — severity levels,
benchmarks, checkpoints, compression rates — strung through a sentence with
slashes or commas. It is a table row read out loud.

| Cut | Why |
|-----|-----|
| `top-1 accuracy is $94.2$ / $89.5$ / $90.1$ / $78.6\%$ across the four corruption levels` | the same sentence already says it: *falls with severity* |
| `pruning order within a layer does not matter, at $71.2$ / $71.6$ / $72.9$ / $72.3\%$` | "does not matter" **is** the reading; the four numbers only prove we looked |
| `$+0.6$pp on A, $+0.9$ on B, $-1.4$ on C and $+0.2$ on D --- bounded by $1.4$pp` | the bound is the claim; the four values are its raw material |
| `median $4$ / $6$ / $3$ / $3$ on A / B / C / D` | one adjective — "single-digit" — carries all four |
| `$52.1\%$ at base, then $55.0$ / $56.8$ / $56.9\%$ at steps $200$ / $500$ / $1000$` | "rises monotonically, flattening after step 500" is the whole content |
| `$76.4\%$ of the decisive atoms within one bond, $95.1\%$ within three, none more than six` | keep the bound the message-passing depth is compared against, drop the ladder under it |

A series always exists to show a **shape** — monotone fall, flat, one condition
out of line. A reader cannot hold four numbers and does not try: they take the
shape word and skip the digits. So write the shape and delete the digits. **A
series is never load-bearing as a series**; if its shape is not worth one word,
the sentence was not worth keeping either.

**Rewrite pattern:** keep the shape word (`falls with severity`, `does not matter`,
`holds level`, `single-digit`, `rises monotonically`), point at the table or
figure if one carries the values, and keep at most the **one** number the
argument turns on — a bound, or a ceiling the series is measured against.

**Not this class** — two values in contrast (`$41.06\%$ when a kept channel
fires on the object and $12.73\%$ when none does`), a range or IQR (`conversion
rates span $0.21$ to $0.47$`), and a pair whose *near-equality* is the claim
(`keeps a median $27.3\%$ of the dense model's FLOPs against a target budget
of $26.9\%$`). Those are comparisons, not enumerations.

**The appendix is not exempt.** The rule that lets an appendix keep
numbers (`paper-table-craft`, *Result numbers in the prose*) exempts *isolated* numbers that no figure carries —
never a series. Appendices are where this class survives a body-only sweep:
every hit of the ruling that created the class was in one.

**Ruling (user 2026-08-24).** 「严格禁止」. Class 1 walks past these: they are
not counts, denominators or pair splits but *results*, each a number the paper
may report. The defect is the enumeration, not the digit.
