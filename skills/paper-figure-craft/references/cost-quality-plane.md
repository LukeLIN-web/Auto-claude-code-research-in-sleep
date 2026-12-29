# paper-figure-craft: the cost–quality plane

Read before drawing systems as points on a cost axis against an error or success axis: a cost–performance chart,
a Pareto plot of models or systems. The conclusion such a figure states is *no other system is both cheaper and
better than ours*, often with a second one: *at our cost, ours beats a cheap mixture of the two extremes*.

The user's model is how labs draw this chart in release posts (user, 2026-12-17, on a square-root plane with a
handful of points: 「感觉优势不大呀, 能不能漂亮一点, 多加一些点, 不同模型 + 不同 ⟨system⟩, 你参考一下 openai/ kimi
各个 lab 他们怎么画这种图的」). Examples: the cost-versus-performance charts in OpenAI's o3 / o4-mini release, whose
text says the new model's cost–performance frontier strictly improves on the old one; Kimi k1.5's token-efficiency
figure, with the authors' variants in one colour and every other model in another; the ARC Prize leaderboard,
cost per task on a log axis against score; Kimi Linear's Figure 1, which marks the one series it calls
Pareto-optimal.

## Which measurements belong together

Before plotting a point, verify that both coordinates describe the same system and setting on the same items
with the same weighting. Compare item IDs, since equal sample sizes can hide different draws. Pairing cost on
a subset with quality on the full set invents an operating point. Compute both on the matched items if the
records allow it. Otherwise keep [separate, labelled panels](bars.md#full-results-and-matched-comparisons).
Check that the points entering one frontier share the evaluation population and cost basis.

## Axes

- **Cost on a log axis when the systems spread over two or more orders of magnitude**, since the reader then
  compares ratios (*ten times cheaper*), which a log axis turns into equal distances. Label the decades with round
  values in the unit (`$0.001`, `$0.01`, `$0.1` per task or per hour), with unlabelled minor ticks at 2–9.
  Otherwise a linear axis from 0, where a zero-cost system simply sits at 0. Not a square-root axis: it squeezes
  the cheap end, where ours usually sits.
- **On a log axis, a zero-cost system sits in a narrow `0` column left of an axis break.** A rule, a timer or a
  signal that calls no model has no place on the axis itself. Draw the break as two short slanted strokes on the axis, and say in the
  caption that those systems cost nothing.
- **Error or success on a linear axis.** A system far above the rest sits beyond a break in this axis, never in a
  squashed panel.
- **A light grid** at the decades and the major quality ticks, in pale grey behind everything, so position can be
  read without a value label. No value is printed at a point.

## Points: the hue is the system's role, the shape is the model

- **One hue per role, not one per system.** Ours takes the accent. The baselines are grouped by what they do (the
  variants that call the expensive model at every step, the prior systems from other papers), one categorical
  hue per group. A system that calls no model is a grey cross. Three or four roles stay readable where seven
  system hues do not, and this is the Kimi k1.5 split, ours against the rest.
- **The marker shape is the model behind the system**: a circle for the default model, then square, triangle,
  diamond. The same shape in two hues says *same model, different system*. This is how one plane shows models ×
  systems.
- **Draw every variant of ours the paper reports** (each model, each budget), all in the accent. More points of
  ours make the region they hold visible. A baseline gets a point for each model it was run with; one run with a
  single model gets one point, and the caption does not imply the others.
- **Place a variant before adding it.** Compute the front over every point the figure would draw (skill
  `neighbor-float-gaps` § Check every coordinate before proposing a float). When a baseline variant sits better
  than a point of ours on both axes, tell the user before drawing it; whether it is drawn follows the project's
  ruling on numbers that weigh against the method.
- **Filled markers with a thin white edge**, so overlapping points stay apart. A hollow marker is kept for the
  matched-cost point below, except in a row of small planes (*One plane per dataset*).

## The region ours holds

- **Shade the region ours dominates** in a pale tint of the accent: everything costlier and worse than some point
  of ours, the union of the quadrants above and to the right of our points. The reader sees in one glance that
  every baseline lies on it or outside our corner. This is the lab chart's *the frontier strictly improves* drawn
  as an area.
- **Draw the Pareto front as a line from the cheapest system to the one with the fewest errors** (user,
  2026-12-17: 「能不能画个帕累托线 连起来. 最便宜 -> 最优. 最前沿」). Compute it over every point the figure draws,
  every role together: the points no other point beats on both axes, sorted by cost, a tie in error keeping the
  cheaper. Join them with straight segments in plot coordinates, dashed, in the ink colour (the line runs through
  several roles, so it takes no role's hue), under the markers. No separate staircase for our own front.
- **Check every label against the line.** The front cuts diagonally through space the labels used to have; a
  label it would cross moves, for example above its point on a short leader line.
- **One bold `Ours` label** in the accent, at our cheapest point. The other points of ours are told apart by shape,
  not by labels.

## Labels and the shape legend

- **Label each baseline directly**, in its role's hue, placed by hand: an anchor and an offset per label per panel,
  and a leader line where a label has to sit away from its point. No legend box for the systems.
- **The shape legend sits on the plane itself**: one row of marker glyph and model name under or inside each plane,
  even when a neighbouring panel lists the models (user, 2026-12-16, 2026-12-18). The caption names the convention
  once (*marker shape: the model*). One clause defines the dashed line (*joins the systems that nothing beats on both axes, from the cheapest to the fewest errors*).

## One plane per dataset

- **One row of small planes, sharing both axes and one legend** (user, 2026-12-26). FrugalGPT (3 planes), AutoMix (5)
  and RouteLLM (3) do this in the body; Conformal Cascade draws one there and 17 in the appendix. The two axes are the
  paper's two headline measures; when both are errors or times, everything above holds except the log axis and the
  `0` column.
- **Draw every dataset that has the same systems and the same labels**, and say in the caption which ones these are. A
  dataset whose labels differ stays in the table. One where ours is off the front is not dropped silently: *Place a
  variant before adding it* above says who decides.
- **The names go into the shared legend.** With one model throughout, the shape tells the systems apart, and every
  marker but ours is hollow so that none is hidden.

## The matched-cost baseline

- The random mixture between the cheap end and the expensive end is the baseline neighbours draw. Mark it at our
  cost with a hollow point: that is the matched-cost comparison, and the prose carries its test.
- The whole mixture line is optional. On a log axis it is a curve, drawn from sampled mixing shares, never a
  straight segment. It is the first thing to drop when the plane is crowded; the hollow point stays.

## The generator checks the caption

The caption's opening (*no other system makes fewer errors at a lower cost*) is checked by the generator over
every point it draws: it exits with an error when a point that is not ours costs no more and errs no more than a
point of ours. Being on the front is a point-estimate statement. Whether a comparison is significant stays in
the prose.

## TikZ mechanics

- Map cost to x in the generator: `x = left + share × (log10 c − lo) / (hi − lo)`, with the `0` column at a fixed
  offset left of the break.
- When x is an expression of a width macro, write it as `a + b*\w` with no parentheses. TikZ cannot parse
  parentheses inside a shifted coordinate (`([shift=…]{expr}, y)`) and stops with *No shape named …*. Put marker
  offsets into the coordinate's own arithmetic rather than a `shift`.
- When the plane sits beside a bar panel, give it a fixed share of the width, so the bar panel does not wrap
  onto a new line.
