# paper-polish steps 3–4: the editor's brief

Read by the owner when step 3 starts, to split the units and write each editor's prompt. The editor does not read this file.

Spawn one fresh subagent per unit, all in one message. A unit is at most about one printed page of in-scope text, cut at a section, subsection or paragraph heading: the slowest editor sets the step's wall time. A scope of one page or less is one unit, captions included: every editor reads the same rule files, whatever the size of its unit. Record each editor's agent id; step 5b sends it more work. Its prompt contains:

1. the target text, with paragraph ids (for a paper, a scratch copy of the unit's `.tex`; the editor never edits the paper directory or an Overleaf clone);
2. the frozen-span list;
3. the overlay section, if any;
4. the ledger files that hold the unit's ids (`ids.tsv` names the reader of each), with the step-2 dispositions;
5. for a paper, the unit's writing rule files (*Writing rules* below), paths only;
6. the evidence paths under `Evidence`;
7. for a paper, the command that builds a scratch copy of the whole paper: `bash <skills>/paper-compile/scripts/build_and_check.sh <copy> <copy>-out`, with the project's TeX Live on `PATH` (no `--ref` or `--base`: the copy is not a git tree). Its short last lines are in `<copy>-out/runts.txt`, for step 5b. The editor reads only that file; the exit code and the FAIL lines are the owner's to judge;
8. this line: `Read <skills>/paper-polish/references/editor-instruction.md first and follow it exactly.` Write `<skills>` out as the absolute path of the skills directory. The owner passes the path and does not read the file or paste it.

The split and premise moves and the 5b substitutions are user rulings (2026-11-16), and so is the merge move (2026-11-20).

## Writing rules

**Writing rules** (papers; user 2026-11-15): the absolute paths of the rule files that can govern the unit's text. The polish never breaks them and fixes every violation it finds: prose by the editor, the rest by the owner (`check.md`). Per unit:
- always: `research-paper-writing/SKILL.md` § Rules (write the section name after the path, as for the craft skills), the paper's `CLAUDE.md`, and the prose rule files that `CLAUDE.md` points to;
- by section, all in `research-paper-writing/references/`: `introduction.md` § What Makes It Persuasive and § Checklist for the introduction, plus `contribution-list.md` § What an item says when the project has the session edit the list; `experiments.md` § Writing Rules and § Ablations for experiments and appendix results; `distinguish-prior-work.md` for the introduction and related work;
- by float: `paper-table-craft/SKILL.md` § Rulings and § What a caption is, and the tables directory's `CLAUDE.md`, when the unit holds a table caption; `paper-figure-craft/SKILL.md` § Rulings and § What a caption is, `research-paper-writing/references/figures.md` and the figures directory's `CLAUDE.md` when it holds a figure caption. Write the two section names after the path in the editor's list: the rest of each craft skill (its procedure, hard stops, measuring and `references/`) is for the session that builds the float, and the editor skips it.

After the path of a rule file longer than about 20 KB, write the sections this unit's text can break, as for the craft skills; the editor reads those sections and skips the rest (user 2026-11-30). A rule file that cannot apply to the unit's text is left out: no edit to the unit can break it, and every editor reads its whole list before it starts. A build or scripts `CLAUDE.md` is the owner's; the editor builds nothing but its scratch copy, with the command the owner gives.
