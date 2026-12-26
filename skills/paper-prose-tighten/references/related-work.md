# paper-prose-tighten: class 11 (related-work sprawl)

Read this when the text in hand is Related Work, or the prior-work paragraph of an introduction.

### 11. Related-work sprawl (相关工作写太多)

The rule lives in `../../shared-references/manuscript-craft.md` (Background /
Related Work): two paragraphs, one per line of prior work. Related work outgrows
it the way the audit log does. Every paper a novelty search turns up earns its
own sentence, every near neighbour earns its own paragraph, and every paragraph
closes on how we differ.

| Cut | Why |
|-----|-----|
| a paragraph for a family the method answers the same way as another (pruners that score weights by magnitude, split off from pruners that score them by gradient) | one line of work; its works join the paragraph whose gap they share |
| `X does A. Y does B. Z does C.`, one sentence per work | one clause per work inside a cluster: `prune by second-order saliency~\cite{x,y,z}` |
| a closing sentence on how our method differs | belongs in the method's Advantages paragraph; the one exception is the sentence that points to the appendix table comparing the systems by design, which states the difference the table shows (user 2026-12-22, `manuscript-craft.md`) |

**Rewrite pattern:** name the lines of work the method answers (usually two: the
systems it builds on and the training it changes). For each, write one
paragraph: the line's shared design in a sentence, its variants as cite
clusters with one clause each, and the gap they all share as the last sentence.
Then diff the cite-key set, which must come back empty:

```bash
keys() { grep -o '\\cite[a-z]*{[^}]*}' | sed 's/^[^{]*{//; s/}$//' | tr ',' '\n' | tr -d ' ' | sort -u; }
diff <(git show HEAD:sec/2_related.tex | keys) <(keys < sec/2_related.tex)
```

Every key stays (Hard stops). A work that shrinks to one key in a cluster is
still cited, and concurrent work is still cited and discussed. The one kind of
paper that is left out, a method trained per benchmark on the tasks it is scored on, is
defined in `manuscript-craft.md` (Background / Related Work); report its key as
a deliberate removal.

**Ruling: user 2026-11-01.**
