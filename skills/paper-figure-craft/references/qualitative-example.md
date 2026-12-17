# paper-figure-craft: building a qualitative example

**A qualitative example shows a mechanism that has been measured, or it is not drawn** (user, 2026-11-21:
「应该放确定机制的, 展示机制的图, 而不是展示一个不清楚的机制」). A strip whose only message is *ours succeeds,
theirs does not* repeats the outcome table with one sample and leaves the reader asking why.

A method diagram can show **what action the method can take**. A claim that it takes that action **more
often** or **with better outcomes** needs the comparison across cases below. Check the frames are available
before promising either figure (step 7).

## A recorded decision in a method diagram

If an overview repeats the main results table while leaving a decision unexplained, use that space to show
where the methods diverge. Keep the pipeline and any example that explains a different decision.

- Find a real pair in the logs. Verify the shared input and the exact version each method saw at the decision.
  A shared task ID alone does not establish a shared state. If the claim turns on identical intermediate
  answers, verify those too.
- Show the shared state once, then the two actions and their actual outputs. For a visual change, align the
  frame time and crop across outputs and include the input detail that makes the difference visible. Check
  each output against the recorded submission. Quote a reason only if the run recorded it.
- Give the full task, checks, responses, decisive excerpt and outcomes in the appendix or an expandable web
  example, reusing the same frames. Separate the frequency of the action among **all eligible cases** from
  wins, ties and losses among **pairs that diverged from the same state**. Include a counterexample when
  the action also hurt, and name evaluated settings where it never occurred.

## A measured difference across cases

1. **Inventory the mechanisms first.** List every statement of the form *system
   A does X more often than system B* that the paper's results support, each with
   its test. Only a tested, detected one gets an example. A reading that came out
   undetected gets no figure, and is recorded as undetected where the results
   live so it is not re-read later.
2. **No reading yet: take it from the recorded runs before drawing.** State the
   behaviour as a per-episode yes / no on recorded quantities (a logged
   scalar, a discrete decision the system made), read it over the whole paired set, and test it
   the way the page's outcome was tested. A definition fixed after looking at
   the data is labelled post hoc on the result page, with what had been seen.
3. **One mechanism, one example figure.** The same mechanism measured in two
   comparisons is one figure, in the comparison whose two runs share a start
   state, so the reader sees one difference.
4. **Pick the example by a written rule, and let the generator assert it.** The
   rule goes in the figure's spec. The generator checks that the example is an
   instance of the reading: the behaviour is *yes* for one system and *no* for
   the other in the read's own per-episode records, not only that the outcomes
   differ.
5. **Draw the measured quantity as its own channel.** For a continuous measurement,
   put a trace under the frames, one line per system on a shared time axis with a
   dot at each frame's time. For a discrete decision, show the branches at the
   decision itself as above.
6. **The caption's takeaway is the set-level statement**, in the strength the
   test supports, followed by *one such state:* and the legend. The numbers go in
   the prose that cites the figure.
7. **Before promising the figure, check the frames can be had.** Runs that
   stored states but no images need a re-render from those states; find out
   whether the renderer covers that task family before scoping the work.
