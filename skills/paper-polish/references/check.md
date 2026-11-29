# paper-polish step 5: check every edit

Read by the owner when step 5 starts, and again when the step-5b cuts come back.

The editor may split a sentence on its line, merge neighbours that share a subject or predicate, and state a premise an evidence file states; a cut line is `%CUT`. Its full instruction is `editor-instruction.md`.

Run `scripts/check_edits.py` on each file of the unit, with its in-scope lines, the terms file and `research-paper-writing/scripts/check_draft.py`. The terms file lists the frozen names and the significance and scope words whose counts must not change. The script does the extraction and comparison in the list below and prints only the paragraphs that need a look; the claim line is the owner's. Take the editor's text one paragraph at a time. A paragraph's edits are taken only if:

- every frozen span is byte-identical (diff them);
- the multiset of numbers, citations / `\cite` keys, `\ref` labels and addresses is unchanged, except numbers step 3 deleted under a named `/paper-prose-tighten` class (and, in a paper, still present in a table) — extract and compare, do not eyeball;
- the claim is unchanged: one line per changed paragraph, what it claimed before and after. A strengthened or weakened scope, an added reason, a dropped qualifier, or a qualifier moved so that it scopes another clause rejects the edit. A scope or premise the text left implicit and the edit now states passes only if the owner finds exactly that scope or premise in the file the change list names;
- the `/paper-prose-tighten` Hard stops hold (the list in its `SKILL.md`; the full entry of each in its `references/hard-stops.md`);
- no new hedge, caveat, concession or meta-narration (re-run the called skills' greps on the result);
- in a paper, no edit adds a writing-rule warning: `check_draft.py` (and `check_figures.py` when a caption changed) on the text before and after; reject an edit that brings in an ERROR or WARN the text did not have;
- the overlay's own checks pass (the rebuttal overlay adds: house-style items present, verdict sentence bare, lint 10).

Every in-scope heading ends at seven words or fewer (`rewrite.md` § 3; user 2026-11-18「标题太长是不可接受的」). `check_edits.py` lists each longer one, edited or not. A heading still over seven words goes back to its editor with step 5b's runts, or to the user when it is frozen.

A rejected edit is dropped, not repaired: keep the earlier sentence. Do not hand-merge half of an edited sentence into the old one. Pull, then apply the taken edits to the real file with `scripts/apply_edits.py`, the rejected lines as `--reject`, then `--write`. Other sessions may have changed the real file since the scratch copy was made, so it works per paragraph. A paragraph where they changed a line the editor also changed keeps their version: its edits are dropped, and its sentences go in the report as changed during the polish and not polished (the next polish's scope picks them up). A paragraph where they changed only other lines gets the edits, and the owner runs the checks above again on the merged paragraph. Never merge by hand. For a paper, also fix the writing-rule violations outside prose (table shading and marks, caption placement, figure type size) that the editor listed or a step-2 checker warning showed: yourself, in their generator, unless the fix would change a number, a claim or what a float shows, which goes to the user. Change generated captions in their generator, rebuild, compile, and run `check_runts.py` for step 5b. Save the change list, each row marked taken or rejected with the check that rejected it, next to the ledger as `edits-<unit>.md`.
