# paper-prose-tighten: class 14 (exception clauses)

Read this whenever a sentence or caption in hand carries `all but`, `except` or a like clause: the rewrite
depends on what the exception is, and deleting the clause alone leaves a false claim. Where the text says
*Escalation*, it means the section of that name in `one-test.md`.

### 14. Exception clauses (例外从句: `all but X`, `except X`)

A claim about every member of a set, followed by the members it does not hold
for: `leads every open-source row on all but Bench-6`, `outperforms every
baseline except Baseline-C`, `Every row but A and B runs Linter L`, `the test
runs over tasks, except on Bench-9`, `under every teacher but Model-M`,
`every linear layer except the output head`. Whoever writes one has checked the
table and seen the cell where the claim fails, so it reads as accurate. But the
exception is the name the reader remembers. In a caption's bold title the
takeaway becomes the cell the method loses, and the clause is a caveat
(Escalation) that also lists the losing cells.

The exception never goes by itself. Deleting `on all but Bench-6` and keeping
`every` is a false claim. The exception goes together with the `every` it
patches, or the claim is restated so it needs no exception. How depends on what
the exception is:

| The exception is | Rewrite |
|---|---|
| a result cell where a baseline is slightly higher and the test does not resolve it | Drop `every` and the exception together, and state the claim in a form that holds without a hole. The bold and underline marks give the per-column ranking. `significantly outperforms Baseline-A on every benchmark and leads every open-source row on all but Bench-6` → `significantly outperforms Baseline-A on every benchmark and leads the open-source rows`. The first half has no exception and keeps its `every`. |
| a cell where a baseline is significantly higher | The `every` claim is false. Delete that claim (Escalation), or restate it over a group the paper already defines (`on the in-domain benchmarks`) when that group is exactly where it holds. Never invent a group to step around the cell. |
| the complement is a group the paper already names | Name the group. `under every teacher but Model-M` → `under each of the three open models`, when the paper introduced the four as Model-M and three open models. |
| a protocol or configuration fact that differs for a few rows, benchmarks or layers | Give each group its own plain statement. If a table column already gives the value per item, partition by that value (`over paired samples …; over tasks …`) and point at the table. If the rows the rule skips simply lack the thing the rule is about, scope the rule to the rows that have it (`Every row but A and B runs Linter L` → `Every row with a verifier runs Linter L`, when A and B run none). If a positive list already follows, delete the exception (`every linear layer except the output head: the attention and MLP projections …` → `the attention and MLP projections …`, when the next sentence freezes every other weight). |

After the rewrite, check two things. Whatever replaces the `every` must be true of
every member it now covers: the group, the scope or the partition. And the fact
the exception carried must still be stated somewhere. A protocol difference
stated nowhere is a hard stop (`hard-stops.md`). A result cell the table shows needs no
prose.

**Not this class:** `other than` meaning `different from` (`predicts a class
other than the target`), and a set defined by what it leaves out when that
definition is the column's (`Unseen leaves those tasks out`). Neither says
something about every member and then takes members back.

**Ruling (user 2026-11-16).** 「论文中不应该出现这些 but <Bench>. except xxx,
应该想想怎么删除这些」.
