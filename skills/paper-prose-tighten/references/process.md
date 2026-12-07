# paper-prose-tighten: classes 2, 3, 8 and 9 (prose about how the work was done)

Read this when you hold a class 2, 3, 8 or 9 candidate and are about to cut or rewrite it.

### 2. Defensive meta-narration

Sentences *about* the paper's own reporting discipline rather than about the
system.

- "We report this rather than claim rotation-invariance."
- "We make none." / "and we claim none."
- "…which is precisely the overstatement this paragraph is guarding against."
- "We report it because a reader is entitled to know that…"
- "This is evaluation hygiene, not a method contribution, and we count it as such."
- "…rather than letting either stand for the other."
- "which we report rather than average away."

These say *"trust us, we were careful."* A reviewer's trust comes from the
protocol section and the tables. Delete the sentence; if it carried a real scope
limit, that limit survives as **one adjective** on the claim (`descriptive`,
`post-hoc`) — not as its own sentence. A *null* is the exception: it gets no
adjective at all (see the null hard stop, `hard-stops.md`).

### 3. Alternatives considered and rejected

Narrating the road not taken. "We initially assumed X… Re-running it disproves
that on two counts." "We logged them as reasons rather than running a separate
arm for each." "The saving was quantified on an earlier two-pass variant…
so that ≈41% is not a property of any number reported here."

Keep the conclusion; delete the journey. If the rejected alternative is itself a
contribution (a falsified construction, a negative control that fired), it earns
**one sentence**, not a paragraph.

### 8. Artifact provenance and hygiene assurance

Sentences whose subject is *how the artifact was produced* rather than what the
system does: which checkpoint was deployed and how it was picked, which split a
curve was flat on, which seed, which stopping rule, what the choice was *not*
made with reference to. They read as reproducibility, which is why they survive
every pass — but reproduction reads the config table, not the prose.

| Cut | Why |
|-----|-----|
| `the released checkpoint is the run's endpoint, fixed without reference to any evaluation signal, so neither pruning level's checkpoint is chosen by benchmark performance` | asserts the absence of cherry-picking; a config table naming the endpoint already carries it |
| `held-out accuracy is flat from step $400$ through $1200$`, in a config-table cell | a second curve nobody plots, on a set nobody else in the paper names |
| `step $1500$, selected by a pre-specified stopping rule inside epoch 2` | the *rule* may be a reproduction fact; `pre-specified` is the assurance — drop that word, keep the rule |
| `on a frozen evaluation subset, accuracy rises across every checkpoint measured` | the subset's identity is bookkeeping; `accuracy rises across the measured checkpoints` is the claim |

**Rewrite pattern:** a checkpoint's *identity* is configuration and belongs in
the config table as a bare value (`step 1200, the run's endpoint`). Everything
about how it was chosen, what it was not chosen by, and what else was flat
where — delete.

**Keep** a provenance fact when a reviewer could otherwise reconstruct a
*different* experiment: the split a headline number is scored on, a train/test
separation, a denominator rule, a protocol the comparison depends on. Those are
hard stops (`hard-stops.md`), not class-8 hits.

Keep the claim, delete the "we checked". An assurance often rides at the end
of a real protocol sentence: cut the sentence at its commas and semicolons and
ask of each piece whether its subject is the system or us.

**When a reviewer flags two class-8 sentences as disagreeing, delete both.**
Naming the two sets they describe spends sentences defending a supporting
claim.

### 9. Process vocabulary (流程/工程术语)

The words we use to *run* experiments, leaking into the words the paper is
*written* in: `preregistered`, `pre-specified`, `criteria frozen before any
results were read`, `frozen before any test number was read`, `the frozen margin`, `a
frozen evaluation set`, `stopping rule`, `early-kill gate`, `acceptance gate`.

Classes 2 and 8 walk straight past these, because a class-9 hit is an
**adjective on a real result**, not a sentence of its own: the noun it modifies
is load-bearing, the sentence survives the paragraph map intact, and nothing
looks deletable. It is also the one class that says nothing to the reader it
means to reassure — a reviewer cannot check that a margin was fixed before the
results were read, so the word is an assertion about our internal timeline, and asserting
it invites the suspicion it was meant to settle.

| Cut | Keep |
|-----|------|
| `a preregistered two-benchmark ablation` | `a two-benchmark ablation` |
| `With criteria frozen before any new results were read, we re-measured …` | `We re-measured …` |
| `non-inferior at a margin frozen before any results were read` | `non-inferior` — the margin's value lives in the appendix |
| `passes the preregistered non-degradation gate` | `does not degrade` |
| `selected on a dev split before any test number` | `selected on a dev split` |
| `well under the $0.40$ early-kill gate` | `well under $0.40$` |
| `the paper's frozen default configuration` | `the paper's default configuration` |

**Rewrite pattern:** delete the modifier, keep the noun. Unlike class 8 the
sentence almost never dies — an ablation that was preregistered is still an
ablation, and the result it reports is untouched.

**Keep** `frozen` in its *technical* sense, which shares the word and nothing
else: `frozen backbone`, `frozen pruning mask`, `frozen BatchNorm statistics`, `frozen
tokenizer`, `frozen protocol` describe weights and configuration that do not
move. `frozen before …` describes when *we* looked. Only the second is a hit.

**Keep** the object a process word modifies when that object scopes the claim: a
non-inferiority **margin** bounds what "non-inferior" means and stays (its
value in the appendix); only the story of when it was fixed goes.

**Ruling (user 2026-08-20).** 「preregistered 都删了, 论文里就不该出现这种工程的术语. 记住」.

Before retiring a whole verification apparatus (a probe, its null, a negative
control) under this class, run the file-drawer hard stop's test (`hard-stops.md`).

The whole-paper sweep for this class (per-term counts, generator strings) is `procedure.md` step 3.
