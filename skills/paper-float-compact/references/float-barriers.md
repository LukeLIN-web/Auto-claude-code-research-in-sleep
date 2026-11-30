# paper-float-compact Step 1b: audit the float barriers

Read when the document loads `placeins`, before planning any merge.

If the document uses `placeins` (`\FloatBarrier` at section starts — common
in appendices), check whether the blank pages are barrier artifacts. Two
signatures:

1. **A barrier fired with a float still deferred.** `\FloatBarrier` forces
   `\newpage` whenever `\@deferlist` is non-empty; the float lands at the top
   of the next page, the few lines of text that spilled with it follow, and
   the page is then ended — a page 70% blank, right before the section start.
2. **The barrier's own `\suppressfloats[t]`.** After the barrier, no top float
   may appear on the page where the new section starts. A section that opens
   with `[t]`-only tables therefore has every float pushed to the *following*
   page: three tables stacked with no text, and the section's figure alone on
   the page after that.

Diagnose in one compile, in a scratch copy:

```bash
sed -i 's/\\usepackage{placeins}/\\usepackage[verbose]{placeins}/' main.tex   # then latexmk
grep -n 'placeins' main.log | grep -E 'Must dump|stuck|lands on'
# "Float barrier ... processed on page 33, lands on page 34" + "Must dump some floats"
#   = signature 1 at that barrier; "Some floats are stuck" = it had to \clearpage.
```

Fixes, cheapest first — all zero content change:

- `\usepackage[above]{placeins}` removes the `\suppressfloats[t]` (signature 2).
  A section's own floats may then sit above its heading on the page where it
  starts; that is the only visible side effect, and it is what plain LaTeX does.
- For signature 1, make the pre-barrier float placeable *before* the barrier:
  `[t]` → `[htbp]` lets it drop in "here" under the page's existing top float
  when the top area is already taken (`\topfraction` × `\textheight` is the
  cap for *stacked* top floats, and a 9-line caption on the float above is
  often what pushes the sum over it). Removing that one barrier also works but
  lets the float drift under the next section's heading.
- `[below]` only matters for `b` floats; it does nothing for a `[t]` table.

Do this before any merge: the barrier fix is a package option plus one
specifier, and the merges you were about to plan may not be needed.

A float never crosses a `\FloatBarrier` or a section boundary: a merge stays
within one section, and a cross-section pairing hurts findability anyway.
