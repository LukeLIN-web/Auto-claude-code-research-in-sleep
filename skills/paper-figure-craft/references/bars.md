# paper-figure-craft: bar charts

Read before drawing bars: cost and time per system, an error or success rate per system, paired control and ours
rows.

## Cost and time (user, 2026-12-14, 2026-12-16)

A column of dollars, tokens, calls, GPU-seconds or wall-clock time leaves the result table for a bar figure
(the ruling row in `SKILL.md` § Rulings). How it is drawn:

- One panel per measure, one row per system or setting, horizontal bars.
- The control above ours: ours in the accent, the control in grey, or in the hue its role has in a neighbouring
  panel (below).
- An axis from zero in the measure's unit, with a few round ticks. No value is printed at a bar or in the caption.
- Rows measured in another unit (a local model's GPU-seconds beside API dollars) get an axis of their own under
  their rows in the same panel, never a shared axis. The hardware type and count go in that axis label or the
  panel title.
- The accuracy or error columns of the same comparison may join as panels on the same rows, so the table goes
  whole.

User, on a table of seconds and calls per episode: 「每局用时和 LLM 调用 非常难看懂」「用时不应该用数字表示」;
on a paper table of error and cost per judge: 「画个图是不是清晰些? price 和时间一样 应该用图 更清晰」. The HTML
form for a readiness page is `paper-readiness-page` §2. The prose may still copy one or two of these numbers as
its sentence's evidence (`paper-table-craft`, *Result numbers in the prose*).

## Bars beside another panel

- **A row's hue follows its role across panels.** When the bars sit beside a cost–quality plane that colours the
  control by its role, the control's bar takes that hue, not grey: one hue, one meaning, across panels too
  (`SKILL.md` § Rulings).
- **A row label may carry the model's marker glyph.** When the rows are models and a neighbouring plane shapes its
  points by model, draw the glyph inline before the model's name; the bar panel is then the plane's shape legend
  (`references/cost-quality-plane.md`).

## Other bars

Pale fills, a darker edge where two fills need separating: `../shared-references/figure-craft.md` §2–3. Its
*number on top of each bar* does not hold for cost and time bars (above), nor where the figure draws both levels
of a difference (`SKILL.md` § Rulings, *No Δ*). An error bar is a quantity, and a label clears its cap
(`SKILL.md` § Rulings).
