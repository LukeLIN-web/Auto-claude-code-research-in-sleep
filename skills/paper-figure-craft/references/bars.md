# paper-figure-craft: bar charts

Read before drawing costs, times, throughput or rates as bars, including a rate split into parts.

## Cost and time

How the ruling *Cost and time are drawn as horizontal bars* (`SKILL.md` § Rulings) is drawn:

- One panel per measure, one row per system or setting, horizontal bars.
- The control above ours: ours in the accent, the control in grey, or in the hue its role has in a neighbouring
  panel (`SKILL.md` § Rulings, *One hue = one meaning*).
- An axis from zero in the measure's unit, with a few round ticks. No value is printed at a bar or in the caption.
  A bar of no length is a thin line at zero, as tall as the bar: left blank, it reads as missing data (user, 2026-12-22).
- Rows measured in another unit (a local model's GPU-seconds beside API dollars) get an axis of their own under
  their rows in the same panel, never a shared axis. The hardware type and count go in that axis label or the
  panel title.
- Accuracy or error can share the rows when it covers the same comparison. Check the
  [items behind both measures](cost-quality-plane.md#which-measurements-belong-together) first.

The HTML form for a readiness page is `paper-readiness-page` `references/build-page.md`. The prose may still copy one or two of these numbers as
its sentence's evidence (`paper-table-craft`, *Result numbers in the prose*).

### Full results and matched comparisons

When a headline compares two systems on matched tasks, draw them together on that sample. Put estimates for
the full set in a separate panel. Label each panel by population and unit. If comparisons used separate samples, say so
even if the samples were the same size. Name the relevant controls, such as common hardware for a replay or
concurrent runs for an API comparison.

Distinguish throughput (tasks per device-hour), cost per task and elapsed time. A finding about one
does not establish an advantage on either of the others.

## Splitting a rate into stacked bars

When the question is *where* a gain appears, compare the same items at each stage, and check whether the first
submission already includes repairs. If one more table column shows both stages, use the table. A test on final
outputs says nothing about an earlier stage, nor that the gap grew between stages.

When a total hides changes in opposite directions, split the existing bar in place. For example, a failed
submission approved on the first review and one approved later are two ways a task can end.

- Classify each item once by the event that defines the outcome. Check that the disjoint parts recover the
  original numerator. If the old rate was per task, both parts use **all tasks** in that row as the denominator.
  Dividing by failures instead would show the composition of failures and make every nonempty bar reach 100%.
- For counts `a` and `b` out of `N`, place boundaries at `0`, `100a/N` and `100(a+b)/N`. Round the total once
  for its label. Check it against the original rate. Draw the parts in the same order in every row. If hue
  identifies the system, use a second cue such as hatching for the stage and show both cues in the legend.
- Say when the early share falls and the later share rises. A change in the two totals alone cannot tell
  whether the same items moved between stages. Mark significance only for the quantity actually tested.

## Bars beside another panel

- **Shared labels require identical row keys in the same order.** Check this in the generator before hiding
  repeated labels. Check denominators too when the panels share a population.
- **Check the drawn lengths.** When print and web use different renderers, derive both from the same raw values.
  Recover each panel's scale from its ticks and check every bar's start and end against it, including internal
  stack boundaries. Correct labels can sit beside stale geometry.
- **A row label may carry the model's marker glyph**, as in the plane beside it. The plane keeps a shape legend of
  its own (`references/cost-quality-plane.md`).

## Other bars

Pale fills, a darker edge where two fills need separating: `../shared-references/figure-craft.md` §2–3. Its
*number on top of each bar* does not hold for cost and time bars (above), nor where the figure draws both levels
of a difference (`SKILL.md` § Rulings, *No Δ*).
