---
name: paper-figure-craft
description: "Design or revise a paper figure, its evidence, caption and layout at publication size. Covers cost–quality plots, cost and time comparisons, stacked rates, method diagrams, showcases and paired examples from real runs. Use for 这个图怎么画, 换个画法, 图太挤, 字太小, 图里字太多, 用图标代替名字, 看不出任务区别, 包装, teaser / showcase 图, 散点图, 帕累托, 花费–性能图, 示意图, 条形图, 堆叠条, 同题对照, 画一个真实案例, caption 写什么, 加一个面板, 'redesign this figure', 'the labels collide', 'can we plot X instead', 'cost vs performance plot'. The project's paper CLAUDE.md owns the build."
argument-hint: "[figure-label-or-script]"
allowed-tools: Bash(*), Read, Write, Edit, Grep, Glob
---

# Paper Figure Craft: one conclusion, one channel per quantity, legible in print

Working on: **$ARGUMENTS**

The prose carries few results numbers (how many: skill `paper-table-craft`), so
a figure is a number-of-record and has to stand alone.

## Where the rulings live

- **This skill**: the user's rulings that hold for every paper.
- **The paper's repo** (its paper / figures CLAUDE.md, or its memory): that
  paper's settled designs and the alternatives already rejected for them, its
  palette, its hand-drawn figures under a content lock, its build. Read it
  before redesigning a figure there. A design it records as settled is not
  re-proposed; reopening it needs the user. (For example its `paper/figures/CLAUDE.md`
  or a palette memory.)

## The one test

> **One figure = one conclusion you can state in a sentence, and every quantity
> the reader is asked to compare gets its own visual channel — position, length,
> or thickness. Never an annotation.**

(user, 2026-08-01) On an alluvial figure, ribbon thickness carries the *flow*
(share of samples that moved) and a paired Δ row on a shared ± axis carries the
*effect*, never Δ printed onto the ribbons.

## Figure types: read the one you are drawing

The rules below hold for every figure. How each kind of figure is drawn lives in its own file; read it before
drawing or redesigning one of that kind.

| Figure | Read | What it settles |
|---|---|---|
| Cost–quality plane: systems as points, cost against error or success (a Pareto plot) | [references/cost-quality-plane.md](references/cost-quality-plane.md) | log cost axis with a `0` column, hue by role and shape by model, the shaded region ours holds, the Pareto front line, the matched-cost point, the generator's check |
| Bars for cost, time, throughput, rates and their components | [references/bars.md](references/bars.md) | matched comparisons, denominators and rounding in stacks, shared rows and scales |
| Schematic: method, protocol, architecture, a Figure 1 method row | [references/schematic.md](references/schematic.md) | labels as structure only, logos for models, constants to the prose |
| Showcase: a gallery of tasks, scenes or inputs, a teaser | [references/showcase.md](references/showcase.md) | one challenge per panel headline, packaging held to the evidence |
| Qualitative examples, including a paired rollout or a decision in a method figure | [references/qualitative-example.md](references/qualitative-example.md) | how to show a recorded decision and what evidence a claim about the whole set needs |

A feature matrix, a sample's composition or a motivating observation drawn after the closest papers:
skill `neighbor-float-gaps` § Drawing each job. Lines and curves have no file of their own yet: the rules below
and `../shared-references/figure-craft.md`.

When the question is **where a gain appears**, compare the same items at clearly defined stages. The first
valid output may already include repairs. If splitting one result column into two shows both stages, use
the existing table. A significance test on final outputs applies only there. A claim that the gap grew
significantly between stages needs a test of that change.

## Rulings (do not relitigate; cite the date if asked to reverse)

| Ruling | Date | Note |
|---|---|---|
| **Caption below the graphic** — `\caption` after `\includegraphics`. (Tables and algorithms take it on top.) | 2026-08-05 | — |
| **Caption content and its gate are `paper-table-craft`'s Rulings rows** *Caption carries no numbers, no pointer at another float* and *A fired caption gate means rewrite the caption whole*; they hold for every figure caption. | — | — |
| **No Δ where the figure already draws both compared levels.** A bar-top `Δ +3.1`, or a `net +142` that subtracts two labelled bars, is the table's banned Δ column in figure clothing — delete it, the reader subtracts. Δ stays only when it is a *plotted* quantity with its own axis and error bars: there it is the figure's one significance channel, a case tables cannot have because tables may not print intervals at all. | 2026-08-23 | Bold-if-significant rides on the Δ label, so it dies with it; how the prose then words significance: `../shared-references/manuscript-craft.md` §2, Experiments. Keep the Δ computation and its SSOT assertions in the generator: what is deleted is the presentation, not the evidence. Check the paper does not already use Δ for something else. |
| **An error bar is a quantity; nothing is drawn over it.** A value label that lands on a whisker — above all one wearing a white `bbox` to punch through it — deletes the figure's second quantity. The label clears the *whisker cap*, not the bar top, and needs no white box once it does. Raising the whisker's z-order is **not** the fix: it only redraws the line through the digits. | 2026-09-21 | Holds for any interval mark: CI cap, percentile whisker, band edge. |
| **`n` is never printed on a figure, subset or not.** A subset is named in words (`large-molecule bucket only`, in the caption or a label), never sized. | 2026-09-09 | User: 图的规则不允许标子集. |
| **Numbers come from an SSOT** — the paper's data files or per-item result artifacts — and a figure is never hand-edited to change a number. | — | Edit the source or the generator, rerun the build; a hand edit to a compiled figure PDF is overwritten. |
| **Cost and time are drawn as horizontal bars, never printed as numbers in a table**, or as the cost axis of a cost–quality plane. A column of dollars, tokens, calls, GPU-seconds or wall-clock time leaves the result table for a figure. How the bars are drawn: [references/bars.md](references/bars.md); the plane: [references/cost-quality-plane.md](references/cost-quality-plane.md). | 2026-12-14, 2026-12-16 | User: 「用时不应该用数字表示」「price 和时间一样 应该用图 更清晰」. |
| **WYSIWYG width law**: `figsize` width **is** the printed width — the include fraction × the width the float occupies: `\columnwidth` for a column float in a two-column venue, `\textwidth` for `figure*` or in a one-column venue. | — | Otherwise `\includegraphics` scales the type along with the drawing. Take both widths from the compiled document (recipe below), never from memory of another venue. |
| **Every printed glyph in 7.5–11 pt** (body text is 10). Do not shrink type to fit; change the layout. | — | Declared ≠ printed: measure it (**Measuring the printed size**). |
| **A symbol may be drawn on a figure only if the reader has met its definition by the page the figure lands on.** Reading order is the compiled PDF's, not the `.tex` order. A figure that prints in §1 carries none of §3's notation: the label is the word the caption or the preceding prose already uses (`member ranking`, `candidate members`, `bias-correction head`). Neither a gloss on the canvas nor a definition in the caption repairs an early symbol; only the word does. | 2026-09-21 | User: 「⟨symbol⟩, ⟨symbol⟩ 啥意思,你这就不符合 paper-jargon-pass」. The test is `paper-jargon-pass`'s figure reader, who holds this figure, its caption and the pages before it, nothing after. A figure in an appendix may use what the body defined. |
| **A symbol drawn on a figure is defined in its caption.** A gloss at the mark that draws it (an edge labelled `M members × T h`, a badge `head φ_bc`) helps and may stay; the caption still carries the definition. | 2026-11-27 | Replaces the 2026-08-30 rule that the caption is not the symbol table. The row above still holds: a symbol the reader has not met by the figure's page is replaced by the word. |
| **One hue = one meaning within a figure, across panels too.** A data colour may not share hue with the structural accent. A legend chip must be drawn exactly like some mark in the figure; magnification marks (zoom outline + cone) are grey dashed so a solid accent outline reads as selection only. | 2026-08-30 | A panel that draws one series in the hue that means *our method* in the next panel reads as our method. Recolour it in its own role's hue and direct-label it at the curve end. |
| **No em dashes in figure labels** — the user reads them as AI-generated. Use `·`, a comma, or a colon; sweep the SVG and its blueprint together. | 2026-08-30 | Prose bans the em dash as well. |

## Colour

The palette's values are the project's, and which hue a paper likes is not a
ruling of this skill (user, 2026-09-01). Read it
where the project keeps it (a palette memory, or a role table plus the figure
template).

**Categories get hues, never a grey ramp** (user, 2026-11-20: 「不要用这么丑的
颜色」).

- Series or stacked parts that are different *kinds* of thing each take a
  distinct hue from the palette's categorical set. A ramp, of greys or of tints
  of one hue, is for an ordered quantity only (a dose, a round number); on
  nominal categories it reads as a magnitude that is not there and prints as a
  dull monochrome block.
- Grey is for what the figure de-emphasises: a baseline, a remainder (`other`,
  the part the conclusion is not about), structure. At most one or two greys in
  a figure, never the whole of it.
- No near-black fills. Fills are mid-tone, light enough that the label on them
  is set in the ink colour; a part that needs white text is too dark.
- A palette with too few categorical hues gets new ones added at its one
  authority, each checked against the hues that already carry a meaning (`ours`,
  the structural accent). Falling back to the neutrals because the palette "ran
  out" is the failure this rule names.
- Tints of one hue with a grey remainder do not meet this rule (user,
  2026-11-20: 「还是太灰了」). Sub-cases of one outcome still get a hue each,
  and so does the remainder.
- A second panel on the same rows is coloured too, in the hue of the part whose
  meaning it shares, not left in neutral grey.

Two more things hold whatever the palette: one hue = one meaning (above), and two
series a reader must tell apart inside one panel get a second channel — marker
or line style — when their colours sit close in lightness. Compute the lightness
instead of eyeballing it, then settle it with `pdftoppm` at print size:

```python
import matplotlib.colors as mc
def L(h):                                     # WCAG relative luminance
    f = lambda c: c/12.92 if c <= 0.03928 else ((c+0.055)/1.055)**2.4
    return sum(k*f(c) for k, c in zip((0.2126, 0.7152, 0.0722), mc.to_rgb(h)))
cr = lambda a, b: round((max(L(a), L(b))+0.05)/(min(L(a), L(b))+0.05), 2)
```

Derive tints with a `blend` from the palette's constants so each hue keeps one
authority; never type a second hex in a figure script.

## Measuring the printed size (do this, do not estimate)

Read the two widths off the compiled document once per venue:

```latex
% after \begin{document}; then: grep -E 'COLW=' main.log   (pt; /72.27 for inches)
\typeout{COLW=\the\columnwidth\space TEXTW=\the\textwidth}
```

(CVPR's widths: `paper-float-compact` § Two-column venues; ICLR's `\textwidth`
is 5.5 in.) Then the WYSIWYG law is checked with one number:
`scale = frac × W / pdf_width_in`, where `W` is the width the float occupies and
`frac` the fraction it is included at.

```python
import fitz                                   # pymupdf
p = fitz.open("figures/<figure>.pdf")[0]
s = frac * W_in / (p.rect.width / 72)         # W_in: \columnwidth or \textwidth, in inches
sz = [sp["size"] * s for b in p.get_text("dict")["blocks"]
      for l in b.get("lines", []) for sp in l["spans"] if sp["text"].strip()]
print(round(p.rect.width / 72, 2), round(s, 3), round(min(sz), 2), round(max(sz), 2))
```

Five things this catches that nothing else does:

- **`frac` is not always what the `\includegraphics` line says.** A figure inside
  a `minipage` is included at the *minipage's* width — `width=\linewidth` in a
  `0.52\textwidth` minipage is `frac = 0.52`.
- **In a two-column venue, `\linewidth` in a `figure` is the column.** A figure
  drawn for the full text width and dropped into a column float prints at about
  half its type size. Decide column float or `figure*` before drawing, and draw
  at that width.
- **`savefig.bbox="tight"` crops the canvas**, so the PDF is narrower than
  `figsize` and the scale must come from the *PDF*, never from `figsize`.
- **The failure signature is `pdf_width_in ≠ frac × W`**, usually with a
  hardcoded `fontsize=` that bypasses the style module's type ladder;
  `grep -n 'fontsize=[0-9]' fig_*.py` is the whole audit.
- **Read the second-smallest size, not the smallest.** Superscript markers and
  subscripts (`*`, `‡`, `A$_1$`) legitimately sit near 6 pt.

## What a caption is

The caption rule for every float, figures included, is `paper-table-craft`
§ What a caption is: **First sentence: the takeaway**, **The takeaway is what
only this float shows**, the legend for *this* float, and the bullets **It
becomes a glossary** (**A caption is not required to be self-contained**) and
**It explains how to read the conclusion**. What a graphic adds:

- A schematic's takeaway is what the method changes.

Length: the target and the 1200-char backstop are `paper-table-craft`'s (§ What
a caption is) and hold for a figure too. One caption ending in a reading
instruction — *"each panel's y-axis is windowed to its own range: read curves
within a panel"* — is not an incomplete caption but a figure whose panels cannot
be compared; fix the axes, not the sentence.

And the reciprocal rule, which is where the duplication actually shows up
(user ruling, 2026-08-03): **on a data plot, appendix prose does not repeat a
number the figure already draws.** Bar-value labels, Δ annotations, flip counts,
error bars, curve endpoints, a rate in a panel title — the prose gives the
direction and whether it was decided, and points. An error bar is sufficient; do
not transcribe the interval into the sentence. Before cutting, open the
corresponding `fig_*.py` and read what it actually labels — one paragraph
routinely mixes drawn numbers with numbers that have no other home.

On a schematic, a constant stripped from the canvas goes to the prose, never into the caption
(`references/schematic.md`).

## Redesign checklist

Reach for these in order; the first fixes most complaints.

1. **Apply the one test.** Two conclusions is two figures, or one figure with
   two rows on a shared axis; a quantity drawn as text on another quantity's
   mark is the bug.
2. **Then fix legibility**, in this order: increase the panel (in a two-column
   venue, consider `figure*`), shorten the labels, rotate or stagger ticks, drop
   a redundant series — **not** reduce the font size.
3. **Render the compiled page at print size and look** (`pdftoppm -r 200 -f N -l N main.pdf page`).
   Check for collisions between legend and panel titles, clipped labels, and
   ticks that the plotting library dropped or unexpectedly reformatted.
4. **If the figure also appears in HTML**, inspect it at phone width even when
   the page passes its overflow check. If scaling makes the labels too small,
   stack the panels and repeat shared row labels beside each. Reuse the same
   panel groups (SVG `<use>`) or render from the same data. Name panels by
   measure in the caption so “right” does not become “below” on a phone.
   Check the legend and marks in both themes when the page supports them.

## Hard stops

- **Never hardcode a clone's directory** in a script — discover it, as the
  project's path helper does.
- **An asset nothing references is a live defect** — it is rebuilt and pushed on
  every build. Check with `ls figures/*.pdf` against
  `grep -rho 'figures/[a-z_0-9]*\.pdf' sections/`.
- **Never delete a scope qualifier from a caption to make it fit.** Rewrite it;
  if the qualifier genuinely does not fit, it was prose to begin with.

## Mechanics live in the project — point, do not copy

| Need | Owner |
|---|---|
| build commands, which python, output paths, the style module (`TEXT_W`, type ladder) | the project's paper CLAUDE.md |
| caption rules as an executable predicate | the project's caption checker, if it has one |
| `.bib` | read-only: skill `citation-audit`, *Bibliography is read-only* |
| co-author annotation macros | they and their notes stay in the source; whether the final strips them is the author's call |
| what the prose may say about a figure | skill `paper-prose-tighten` |
| tables | skill `paper-table-craft` |
| where a float lands, two-column placement | skill `paper-float-compact` |

Sweep across figures, not just within one: one benchmark, one spelling; one
convention per mark in every figure that uses it; and no number a figure already
draws repeated in the prose. Those are invisible from a single figure.
