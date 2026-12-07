# paper-prose-tighten: class 12 (wordy phrases)

Read this when you hold a class 12 candidate and are about to reword it, and when clearing a short last line
(`paper-polish` step 5b).

### 12. Wordy phrases (能用少词就不用多词)

Several words where one word the reader already knows says the same thing.
Drafting from notes, the agent describes a property instead of naming it. Each
cut saves a word or two, so the class is many small edits, not one big one.

| Cut | Write |
|-----|-------|
| `can carry out cross-file and loosely worded completion requests` | `can follow cross-file and vague completion requests` |
| `We refer to the drafter together with the verifier and the test runner it calls as the system` | `We call the drafter, verifier and test runner the system` |
| `It meets the repository's private APIs ... for the first time at deployment` | `It first meets the repository's private APIs ... at deployment` |
| `trains on the public split together with the files collected on ...` | `trains on the public split and the files collected on ...` |
| `none of them in Bench-7's evaluation set` | `none in Bench-7's evaluation set` |
| `calls linting or formatting tools` | `calls lint or format tools` (the method section's name for them) |
| `with the drafter fine-tuned on X, the system succeeds significantly less often than with the frozen drafter` | `fine-tuning on X performs significantly worse than the frozen drafter baseline` |
| `succeeds significantly more often than with it fine-tuned on Y` | `achieves significantly higher success rates than fine-tuning on Y` |
| `The type annotations are what make fine-tuning help` | `The type annotations are the primary driver` |
| `fine-tuned, half and half with The Stack, on the in-house repositories` | `fine-tuned on the in-house repositories mixed 1:1 with The Stack` |
| `fine-tuning the drafter has been reported to lower the success of the whole pipeline` | `naively fine-tuning the drafter often degrades overall pipeline success` |

**Rewrite pattern:** first look for a word the paper already uses (`vague` is
already the paper's word for underspecified requests; `lint and format tools` is the method
section's term), then for the field's usual word or phrase. Swap only when the
short form means the same thing.

**Comparisons take the field's result verbs.** `X performs (significantly)
worse than Y`, `X achieves (significantly) higher success rates than Y`, `X
(significantly) outperforms Y`, never `the system succeeds (significantly)
less / more often with X than with Y`. The thing compared becomes the subject
(`fine-tuning on The Stack alone performs worse than ...`), and the comparator is
named as a baseline, not as a second `with` clause. `more often` stays only for
how often a behavior happens (`imports the named module first more often`), not
for success.

**Not this class** (all from the same draft, all kept):

| Kept | Why |
|------|-----|
| `is not significantly different from` | an allowed wording for a null that matters (`rulings.md` §1) |
| `leaves the verifier in place` | `unchanged` says something else |

Also kept: a qualifier that is the claim or bounds it (`significantly`,
`new repositories from the same crawl`), a term the paper defines
(`lint-guided decoding`), and official benchmark and model names.

**Read every sentence; grep only helps with recall.**

Before keeping a phrase because no single word replaces it, try the field's
standard phrasing.

Cutting words reflows paragraphs; the short last lines a pass leaves are
cleared with cuts from this class in `paper-polish` step 5b.

**Rulings.** User 2026-11-03: 「论文应该能用少词的就不要用多个词, 比如 loose worded
就应该写成 vague」. User 2026-11-11: 「performs worse 是对的, succeeds less often
是不好的写法」.
