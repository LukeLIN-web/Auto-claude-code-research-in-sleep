# paper-figure-craft: schematics

Read before drawing or editing a method, protocol or architecture figure, the method row of a Figure 1
included. Drawing it as an SVG under a content lock is skill `figure-spec`; this file says what may be on it.
A schematic's caption opens with what the method changes (`SKILL.md` § What a caption is).
If the change is a choice the method makes, see
[how to show the decision on a real pair](qualitative-example.md#a-recorded-decision-in-a-method-diagram).

## Rulings

| Ruling | Date | Note |
|---|---|---|
| **A schematic's labels are structure and symbols only.** | 2026-09-21 | Below, *A constant goes to the prose*. |
| **A model with a recognisable logo is drawn as its logo, and each box carries one short label.** The logo replaces the model's name (the backbone, a VLA, a simulator); the same logo drawn twice says *the same model*, so no "same model" label. A box keeps one line: a second line that restates the caption (which tasks, how a gate pairs runs, which sub-steps) goes, and an arrow replaces a label that only points at another box ("frozen, from the panel below"). The caption names the model once in full, name and size: that is the logo's legend. | 2026-12-14 | User: 「感觉字太多了点, 可以用 ⟨model⟩ 的图标 替代 ⟨model⟩ 这个字」. In an SVG, take the mark's path from a permissively licensed icon set (e.g. lobehub icons, MIT), define it once as a `<symbol>` and `<use>` it; keep the brand colour, with a dark-mode variant whose contrast against the box fill is at least 3 (`cr()` in `SKILL.md` § Colour). |

The symbol rules in `SKILL.md` § Rulings hold here as everywhere: a symbol only where the reader has met it by
the figure's page, and defined in the caption.

## A constant goes to the prose (user, 2026-09-21)

A schematic draws no measurement, so a constant printed on it (`T h lead steps, fixed by the clock`,
`M = 8 members`, `keep top K = 3`, `n fields per step`, `one worker`) is prose copied onto the canvas, and a
second authority for a value that will change. **Strip it; the prose is its home**, and config constants are
already allowed there. What stays is structure and symbols: group names, row names, stage names, axis tick names,
a symbol badge (`head φ_bc`), a one-word gloss on a mark that has no other name (`reserved`).

- **The test**: delete the label. Is the structure still recognisable? Then it goes. What survives the test
  stays, in the shortest word that works.
- **Check the prose has a landing spot before deleting.** If it does not, write the prose first. Do **not** move
  it into the caption: the caption is the graphic's legend, not a second body text.
