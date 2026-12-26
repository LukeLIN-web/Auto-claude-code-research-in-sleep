# paper-prose-tighten: Hard stops, the full entries

Read an entry here when a cut or rewrite you are about to make touches its one-line form in `SKILL.md`
(Hard stops); the entries keep that list's order.

Deleting text must never upgrade a claim.

- **Never let a deletion turn a null into a win.** State which cells were
  resolved and stop there: by default delete the whole null-labelling clause
  rather than swapping it for `no difference` / `unaffected` / `flat`, which
  asserts the null instead of declining to name it. Which words a null may
  still carry, and when, is the user's ruling in `rulings.md` §1; a project's paper `CLAUDE.md` may differ, and wins. `descriptive` and
  `post-hoc` scope a claim rather than label a null, and stay.
- **Never let a null carry a conclusion about what the method needs.** A variant
  that drops a component and is not significantly different from the full recipe
  supports `achieves comparable performance`, nothing more. `does not require X`,
  `X is unnecessary` and `works without X` are capability claims the comparison
  did not test: write the comparison and let the reader draw it. This applies when
  writing the sentence too, not only when cutting (user 2026-11-19).
- **Never call a result an orphan because it weighs against a claim.** A result
  that bounds or contradicts a claim the paper makes bears on that claim and
  stays; "supports no claim" means it bears on none, in either direction. Cutting
  the unfavourable half of a comparison under the One Test is cherry-picking.
- **Never delete a denominator that scopes the claim** (full-denominator rules).
  A stratum's or subset's n is not one: it goes (class 1, `numbers.md`; user
  2026-08-25).
- **Never leave a protocol difference stated nowhere** — different hardware,
  dropped-failure denominator, different budget. This is a stop on the *fact*,
  not on any particular sentence: the concessive clause carrying it is usually
  deletable, because the passage almost always states the same fact positively a
  sentence or two later. Check first (see class 6's "concessive scope hedge", `pivots.md`),
  then delete the hedge or restate it positively — never both, never neither.
  A false pivot's negated half (class 6) is the same case: when it is the only
  place a protocol or scope fact is stated (`a held-out annotator, not the
  benchmark script, scores each answer`), the fact stays, restated positively
  (`scores each answer in place of the benchmark script`; `same-weights,
  cross-protocol comparison`).
- **Never delete numbers from tables or captions.** This skill edits *prose* (`SKILL.md`, Scope).
- **Never delete a citation or `\cite` key.**
- **Never delete a disclosure that an earlier pre-specified analysis read
  differently** ("an earlier pre-registered subset had shown little effect; the
  full read supersedes it"). It parses as class-3 journey narration, but
  deleting it hides a discordant prior analysis — a prose file-drawer that
  upgrades the surviving claim's apparent robustness. Refer it to the author;
  the user's usual answer is delete, but the agent never deletes it on its own.
  When the author rules *delete*, or before retiring a verification apparatus
  under class 8 or 9, verify one thing first and say it back: **is any reported
  number scored on the artifact whose history you are erasing?** If none is
  (say, the artifact is training data and every result is benchmark accuracy),
  the deletion retires a discarded *build*. If one is, it is scope, not process,
  and it stays.
- **Never delete a duplicate before checking it is one.** Grep the copy's
  distinguishing noun across the sections first: a result it alone carries
  moves into the owning section instead. Before moving text to the appendix,
  grep the appendix for a pointer back to it (`\S\ref{sec:...}`, "the rule of
  §4"); if one exists, keep a one-sentence version in the body.
- **Never rewrite a paragraph a co-author hand-edited** (user 2026-08-31
  「以后 agent 不要改这种人改过的语句。」). Signs, most reliable first: (1) a `^% `
  line of old wording in or right beside the paragraph (`grep -n '^% ' <file>`):
  the live line is theirs, the `%` lines are the sentences they replaced, and the
  whole paragraph is out of scope; (2) hand-typing marks: a LaTeX slip (`600,s`
  missing its backslash), a macro spelled unlike the rest of the file, hard wraps
  near 80 columns where agent prose is one line per paragraph; (3) a paragraph
  right after a `% \textcolor{}{...}` note that answers it. Leave it and report it
  as untouched. A `%` line of old wording is never cleaned, like a co-author's
  note macro (`paper-compile`). Judge paragraph by paragraph, never skip a whole
  file. How the owner finds the human version, and puts a paragraph back after a
  mistake: `procedure.md`.

Rule of thumb: cut what proves *diligence*; keep what bounds *scope*.
