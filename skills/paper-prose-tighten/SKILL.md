---
name: paper-prose-tighten
description: "Cut filler from paper prose while holding every claim constant: anything that supports no claim of the paper, repeats, value series, exception clauses, piled caveats, wordy phrases. Use when user says \"没有支持任何论点\", \"这句支持什么论点\", \"这个放这里干嘛\", \"不应该出现 all but / except\", \"例外从句\", \"论文废话太多\", \"caveat 太多\", \"越讲越乱\", \"别解释了\", \"不要罗列数量\", \"清理废话\", \"无中生有\", \"错误的转折\", \"我要删减文字\", \"为啥这么多页\", \"附录太长\", \"删减和论点无关的东西\", \"why is this 40 pages\", \"不该出现这种工程的术语\", \"related work 太长\", \"能用少词就不用多词\", \"重复也太多了\", \"说一次就行\", \"前后对不上\", \"tighten the prose\", \"cut the filler\", \"too wordy\", or before submission when sections read like an audit log."
argument-hint: "[paper-directory-or-section-files]"
allowed-tools: Bash(*), Read, Write, Edit, Grep, Glob
---

# Paper Prose Tighten: Cut the Audit Log Out of the Argument

Tighten the prose of: **$ARGUMENTS**

This skill deletes text while holding the claim constant; it never settles what
the claim should be. Run it **after** the claims are settled, and after
`/paper-claim-audit`: that audit fixes text that is *wrong*, this one deletes
text that is *empty*.

## The One Test

For every sentence, every number inside it, and every larger unit (a paragraph,
a reported experiment, an example, a method detail, a pointer to a float):

> **Which claim of the paper does it support?**

Name the claim. No claim → delete it. Not soften, not shorten, not move to a
quieter spot in the main text. Delete. (User ruling 2026-11-21.)

A unit supports a claim when it **states** it, is **evidence** for it (a result,
a comparison, the reason for a gain, a confound ruled out), **defines** what it
is about (a term, the setup, a protocol constant a column uses), or **bounds**
it (a denominator, a scope limit, a result that weighs against it). Nothing else
earns a place: that it is true, took effort, is interesting, that a reviewer
might ask, or that it was already in the draft is not a claim. The check from the
reader's side: deleting it changes nothing a reviewer would believe or decide.
The claim must be one the paper makes (the abstract, a contribution, a section's
verdict); the skill never adds one.

## The Fourteen Cut Classes

The class numbers are fixed; other skills cite them. A row is enough to
recognise a candidate. Open a class's file under `references/` only when you
hold a candidate of that class and are about to cut or rewrite it; a pass with
no candidate of a class never reads its file.

| # | Class | A sentence like | Do | Detail |
|---|---|---|---|---|
| 1 | Bookkeeping enumerations | `an exact $64{:}64$ split of the discordant pairs` | keep the qualitative fact, drop the arithmetic; keep a count that *is* the finding or scopes it | [numbers.md](references/numbers.md) |
| 2 | Defensive meta-narration | `We report this rather than claim rotation-invariance.` | delete; a real scope limit survives as one adjective (`descriptive`, `post-hoc`) | [process.md](references/process.md) |
| 3 | Alternatives considered and rejected | `We initially assumed X… Re-running it disproves that` | keep the conclusion, delete the journey | [process.md](references/process.md) |
| 4 | Restatement and hedge stacking | the same fact in the topic sentence, in the middle, and in the closing "therefore" sentence; hedges layered onto already-hedged claims ("consistent with", "we read as", "in the sense that", "not in the sense that") | keep one instance, at the position where the reader needs it | this row is the whole class |
| 5 | Narrated absences (无中生有) | `Benchmark X publishes no row for this backbone` | gap visible in the float → one terse legend clause; invisible → delete; keep when the absence is the claim or a protocol fact | [pivots.md](references/pivots.md) |
| 6 | False pivots (错误的转折) | `X rather than Y`, `not A but B`, where Y / A is a reading nobody proposed | keep the positive half; a negated half that names a row the paper runs or a cited alternative is not a pivot; a protocol fact stated only in the negated half is restated positively | [pivots.md](references/pivots.md) |
| 7 | Cross-section duplication (跨节重复) | the same content in two sections | the section that derives it keeps it, the other keeps a claim plus `\S\ref{}`; keep both when the second has a number, comparison or mechanism the first lacks; a frozen contribution bullet is reported, not edited | [duplication.md](references/duplication.md) |
| 8 | Artifact provenance and hygiene assurance | `the released checkpoint is … fixed without reference to any evaluation signal` | identity goes in the config table as a bare value; how it was chosen goes | [process.md](references/process.md) |
| 9 | Process vocabulary (流程/工程术语) | `a preregistered two-benchmark ablation`, `frozen before any results were read` | delete the modifier, keep the noun; technical `frozen backbone` stays | [process.md](references/process.md) |
| 10 | Value series across conditions (罗列) | `$94.2$ / $89.5$ / $90.1$ / $78.6\%$ across the four corruption levels` | write the shape word, keep at most one number; the appendix is not exempt | [numbers.md](references/numbers.md) |
| 11 | Related-work sprawl (相关工作写太多) | one sentence per cited work, a paragraph per family | two paragraphs, cite clusters, every `\cite` key kept | [related-work.md](references/related-work.md) |
| 12 | Wordy phrases (能用少词就不用多词) | `carry out … loosely worded … requests` → `follow … vague … requests` | a word the paper already uses first, then the field's; comparisons take result verbs (`performs worse than`, `outperforms`), never `succeeds less often with`; `more often` stays for how often a behavior happens; `is not significantly different from` stays | [wordy.md](references/wordy.md) |
| 13 | One comparison split across sentences, and copies that disagree | `On Bench-3 our method also significantly outperforms the drafter alone.` after two sentences with the same verb and baseline | one sentence per baseline; a copy that disagrees with Results is fixed to Results; abstract and contribution list, while frozen (`../paper-polish/references/inputs.md`), are reported, not edited | [duplication.md](references/duplication.md) |
| 14 | Exception clauses (例外从句: `all but X`, `except X`) | `leads every open-source row on all but Bench-6` | the exception goes together with the `every` it patches, never alone; always read the file | [exceptions.md](references/exceptions.md) |

## Hard stops

Deleting text must never upgrade a claim. Rule of thumb: cut what proves
*diligence*; keep what bounds *scope*. Check every cut and rewrite against this
list before making it; when a line applies, read its entry in
[references/hard-stops.md](references/hard-stops.md) (same order) first.

- Never let a deletion turn a null into a win.
- Never let a null carry a conclusion about what the method needs (`does not require X`).
- Never call a result an orphan because it weighs against a claim.
- Never delete a denominator that scopes the claim.
- Never leave a protocol difference stated nowhere (the fact stays; its concessive clause may go).
- Never delete numbers from tables or captions: this skill edits prose.
- Never delete a citation or `\cite` key.
- Never delete a disclosure that an earlier pre-specified analysis read differently; refer it to the author.
- Never delete a duplicate before checking it is one, or move text to the appendix that a pointer there still needs.
- Never rewrite a paragraph a co-author hand-edited (a `%` line of old wording beside it, hand-typing marks).

## When to read what

| You are | Read |
|---|---|
| an editor handed lines or a caption (`/paper-polish` step 3) | nothing beyond this file until a candidate sends you to its class file, a hard stop applies, or you are about to change a sentence a row below names; never `procedure.md` |
| clearing a short last line (`/paper-polish` step 5b) | [references/wordy.md](references/wordy.md) |
| the owner of a pass over whole sections or a whole paper | [references/procedure.md](references/procedure.md) first (the paragraph map, the only place classes 7 and 11 and paragraphs over ~250 words show up; the inventory greps; classify, edit, verify the claim set, compile; re-runs), then [references/duplication.md](references/duplication.md) |
| asked why the draft is so long, or to cut what no claim needs from a whole paper or its appendix | [references/procedure.md](references/procedure.md) § A draft that is too long, then its steps 1, 6 and 7 |
| editing Related Work | [references/related-work.md](references/related-work.md) |
| writing or editing a result sentence, a comparison or a null | [references/rulings.md](references/rulings.md) § 1, 6, 7, 9, 11, 12; beside a published number the paper calls incomparable, also § 4 |
| holding a word the user may have ruled on (`arm`, `budget`, a ledger word), a dash, or a sentence of 45 words or more | the same file, § 3 |
| editing the Introduction's critique of prior work | the same file, § 8 |
| editing a comparison with prior methods, or Related Work | the same file, § 10 |
| the owner, before adding a paragraph, a table or an appendix section; with a sentence whose source nobody finds; with a reviewer's question about a sentence | the same file, § 2; § 5; § 13 |
| judging a unit larger than a sentence, a unit that supports a claim the paper never states, or the numbers of a results section | [references/one-test.md](references/one-test.md) |
| told the explanation itself is the problem (「caveat 太多」「越讲越乱」「别解释了」), or holding a claim that survives only behind a pile of caveats | [references/one-test.md](references/one-test.md) § Escalation |

`rulings.md` (the user's dated rulings no class carries) is read by section, never whole:
`awk '/^## /{p=/^## (1|6|7|9|11|12)\./} p' references/rulings.md`.

**Scope.** Main text first (`\section` bodies), appendix second. Tables,
captions and figure code belong to `paper-table-craft` / `paper-figure-craft`;
touch them here only to sweep class 5, 6, 8, 9, 12 and 14 leakage, and never to decide
what a caption should contain. Cut a generated caption (an `AUTO-GENERATED`
header) in its generator script, or the next build resurrects the sentence.

## Reporting

Report as: sections touched, what was cut by class (1–14) or by the One Test
(units that supported no claim, each with one line on what it was), and explicitly
**what was kept and why** — the kept-list is the evidence that tightening did
not become overclaiming. For each cross-section duplicate, name the copy that
stays and why (the section that derives it). Do not report a "% reduction" as
the headline; the headline is that the argument reads straight through.

## Re-runs

A second pass over text this skill already tightened can still find cuts the
first one missed, so re-running is fine. The bar does not move: a pass that
finds nothing safe to cut says so, and never starts on scope qualifiers to
justify itself.
