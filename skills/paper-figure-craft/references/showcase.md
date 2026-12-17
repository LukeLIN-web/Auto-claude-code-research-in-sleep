# paper-figure-craft: showcase figures

Read before drawing a gallery of tasks, scenes or inputs: a benchmark overview, a teaser.

## A showcase figure is packaging (user, 2026-11-01)

A gallery of tasks, scenes or inputs (a benchmark overview, a teaser) exists to
**sell the breadth**: the reader should see at a glance how the panels differ and
why each one is hard. A grid of scenes labelled only by dataset name fails that.
The user's model: ScheduleGen (arXiv 2610.39429) Figure 1, whose caption claims
it "can handle long-horizon contact manipulation, challenging reset
distributions, cluttered layouts, and multi-arm scenarios", one panel each.

- **Each panel's headline names its challenge** in the field's own vocabulary:
  a short noun phrase such as *fine-grained categories*, *heavy
  occlusion*, *cluttered layouts*, *low-light capture*,
  *multi-object scenes*, *distribution shift*, *mid-sequence domain change*,
  *rare / long-tail / out-of-vocabulary classes*. The dataset name drops
  to a small chip on the image.
- **The caption's first sentence lists the challenges as one span** ("Our
  evaluation spans A, B, C and D"), then says what a panel is.
- **Pick the instance that shows the challenge, and show it the way it
  happens.** A temporal challenge (a change during execution, a recovery) gets a
  before / after pair from the same episode, not a start frame. Take inputs that
  stress the claim (gulucaptain/Best-Paper-Writing-Skill `references/figures.md`,
  showcase type).
- **Packaging never outruns the evidence.** Each headline must be true of the
  instance drawn: check its split, corruption type or track in the benchmark's
  own definition and in the sample's metadata. A clean control sample cannot carry
  *mid-sequence domain change*; a fog case is *weather corruption*,
  not *visual corruption* in general.
