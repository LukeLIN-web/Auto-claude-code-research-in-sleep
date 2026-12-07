# paper-prose-tighten: classes 5 and 6 (narrated absences, false pivots)

Read this when you hold a class 5 or class 6 candidate and are about to cut or rewrite it.

### 5. Narrated absences (无中生有)

Prose whose grammatical subject is something that does not exist:

- "Benchmark X publishes no row for this backbone and has no column for it."
- "X does not report Y for this setting."
- "No official number exists for Z."

A full sentence spent on an empty cell, an experiment nobody ran, a baseline
nobody published. It reads like diligent disclosure — which is why it survives
draft after draft. The deciding test: **can the reader see the gap in the
artifact?** A dash in a cell, a reduced $n$, a row missing from an enumerated
suite — visible, so the absence is load-bearing and lives as one terse legend
clause (`a dash = none published`; `Benchmark X has no baseline arm.`),
never as a narrative sentence. An entity that was never in the table at all —
invisible, delete. The same surface shape gets both verdicts: the two examples
above differ only in whether the table shows the hole being explained.

This class concentrates **in captions**, where authors explain table gaps:
sweep captions for it too, and cut a generated caption (an `AUTO-GENERATED`
header) in its generator script, or the next build resurrects the sentence.

**Keep** an absence statement also when the absence *is* the claim ("no prior
benchmark evaluates X and Y jointly" as a motivation sentence)
or when it states a protocol fact a reviewer would otherwise assume the other
way ("no test-set molecules appear in training").

### 6. False pivots (错误的转折)

A claim delivered as the correction of an alternative nobody proposed: the
sentence erects a reading, negates it, and only then states the claim. The
negated half is the author debating themselves; the positive half is the whole
content.

**Not this class:** a negated half that names something real: a row or variant
the paper runs, a cited alternative (`fine-tuned on the in-house repositories
instead of on The Stack`, when both fine-tunings are rows of the table). Only a
reading nobody proposed is a pivot.

- "The advantage is also not reducible to the filters the pruner had to
  drop: sorting the same images by the share of the dense model's filters the
  baseline kept, \method leads inside every level of that sparsity." →
  "\method leads at every level of the baseline's sparsity." The
  reviewer had not yet formed the reading being rebutted.
- "X rather than Y" where Y is the author's own invention: delete "rather
  than Y", keep X. "the grid is ordered by two properties of the molecules
  rather than by the dataset" → "the grid is ordered by two properties of
  the molecules."
- "not A but B" → "B".

**Rewrite pattern:** delete everything from the pivot word on ("rather than
…", "not … but", "is not reducible to …") and let the positive claim stand
alone. If the sentence opens with the negation, the rewrite is the positive
claim, stated directly. When the negated half is the only place a protocol or
scope fact is stated, the fact stays, restated positively: the
protocol-difference entry of `hard-stops.md`.

**Field notes.**
(a) Sweep headers, titles and captions by eye: sentence-lead negations ("Nor
is the gain fully accounted for by…"), negative `\paragraph` headers, caption
bold titles ("The resolution, not the dataset, sets…") and question-form
section titles do not match a "rather than" grep.
(b) Deleting the "rather than Y" tail is usually scope-safe because the
surviving X carries the scope itself ("a same-hardware anchor", "third-party
reads", "systems as published"). When it does not, the same entry of `hard-stops.md` applies.
(c) **The concessive scope hedge** — `X, although Y`, `X, each a Y`,
`although X grows, Y is bounded` — is a class-6 shape even when Y is real
scope, and it is the highest-yield sub-shape left after the obvious pivots
are gone. It looks like a hard stop, but the passage usually states the same
scope **positively** a sentence or a subsection away, and then the hedge is
class-4 restatement.

**The procedure, in order:** grep the scope's own noun (`hardware`, `forwards`,
`denominator`) across the passage and the neighbouring section. Scope found
stated positively → delete the concessive, nothing is lost. Scope found
nowhere else → move it into the sentence that owns it as a plain assertion,
then delete the concessive. Do not reinstate the concessive as the fix.

**Ruling (user 2026-08-05).** Every false pivot goes. "The reader would assume
it by default" and "the negated half is a hedge" are not exceptions; an opening
negation (`The advantage is not reducible to Z: …`) becomes the positive
statement. Why: it sets up a target and then knocks it down before the reviewer
has formed that reading; it is only length. A `, not ` inside a table cell stays
under the rule that this skill does not edit tables; the author decides.

**Repo ruling (2026-08-20).** The author's words: 「范围 也删了 … 防止「全都是
⟨property⟩」的过度主张, 不同 ⟨setup⟩ 这些都要删」. Author-facing framing
matters here: do not answer this instruction with a defence of the hard stop.
Run the grep, report where the scope still lands, and cut.
