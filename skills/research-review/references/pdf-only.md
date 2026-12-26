# PDF-only mode (`— input: pdf`)

The reviewer judges the paper a conference reviewer would receive: no source, no
comments left in the `.tex`, no result files, no project notes. The mode covers
both threads of a manuscript and every round.

1. **Review directory.** Compile the manuscript, then put the PDF alone in a new,
   empty directory outside the project tree. This directory is the reviewer's
   cwd, and Step 2's prompt files are built in it:
   ```bash
   python3 <this skill's dir>/scripts/build_prompts.py --pdf <review dir>/<file>.pdf \
     --venue "<VENUE>" --venue-form <form> --status "<which pages are frozen and which can still change>"
   ```
   The script writes the brief as well; do not copy an earlier round's. From
   round 2 on, write the updated brief into the review directory and pass it with
   `--round <N> --brief <file>`. A brief written by hand lists no source file, no
   figure or table directory, and no path into the project.
2. **Anchors.** The reviewer anchors each finding to a page, a section, a figure
   or table number as printed, and a quoted sentence; it cannot give a file and
   line. The executor maps each anchor to the source during the spot-check. The
   anchor rule and its four cases are unchanged.
3. **Checkers.** Step 1's mechanical checkers still run on the source.
4. **Scope check.** When a thread returns, run `save_thread.py` (*Review Tracing*)
   with `--review-dir <review dir>`. It prints every path the thread opened
   outside the review directory and exits 1 when there is one. A finding that
   rests on such a file is dropped as an anchor that does not hold (case 2), and
   the report records what was read. A read-only sandbox does not confine reads
   to the cwd, so this check is what enforces the mode.
5. **Report.** Each report's first paragraph states that the reviewer saw only
   the PDF.

A finding that the PDF cannot settle (for example, whether two tables share a
set of episodes) arrives as `No direct evidence found in the manuscript.` and is
handled as case 3: the paper should say it, or the executor confirms from the
source that it already does and drops the finding.
