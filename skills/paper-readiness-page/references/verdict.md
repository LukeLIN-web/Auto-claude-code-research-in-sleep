# Judging the results (paper-readiness-page)

Read before writing or changing the verdict sentence, a weakness or the gaps table. A path that starts with `../` starts from the skill's real directory, as in `SKILL.md`.

## Read first

- The contribution page (the method statements and their "cannot claim" lists), each method's result pages, the project's novelty pages, and the todo ledger. Find them with `python3 "$(readlink -f "<this skill's dir>")/../genidea/scripts/find_pages.py"`, run from the project's checkout: it lists them with the paths the project's rule file names first.
- A contribution is a method that works, never a finding (same rule as genidea). Judge per method: which setting, against which baseline, which gain is significant, on how many base models and benchmarks, on the test split or only the development split. Analyses sit under the method they support; they never get a row of their own. A method with several steps or design choices is still one row, read for the whole method against its baseline: one step against the stage before it (looking at the render against error feedback alone), or one variant against another (no history against full history), is an analysis and goes in a design-choice table under the verdict.

## The verdict

- One sentence: which method can carry the paper, and what the others are (parts of it, or appendix material).
- The weaknesses a reviewer will hit first, at most three, each tied to a reading: novelty that lives in design choices rather than in the idea itself; a benchmark where the main comparison is not detected; base-model or benchmark coverage that stops short (for example the strongest base on one benchmark only); an external baseline run on part of a split; one chain or one seed per item; cost. After each weakness, name the ledger item that would close it and its state, or say none exists and propose one.
- The gaps are empty cells in tables the project already has, never a new setting. For each gap read its ledger line and say its state as written there: open, claimed and running, design only, or shelved with the recorded reason. Do not present a shelved cell as the next step without its reason.
- Before naming a deadline, read it from the project's venue note.

## The reply

The reply after a judgment, or after an update that moved the verdict: the verdict sentence (and whether it moved since the last version), the weaknesses each with the item that closes it, the link, the gaps with their ledger state, and last what changed on the page, in a line or two, and what it leaves out.
