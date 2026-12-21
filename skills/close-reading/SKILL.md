---
name: close-reading
description: Close-read one paper from its LaTeX source to answer a specific question about it (how labels are built, thresholds, inference cadence, what an ablation compares, what is and is not reported). Use when the user says 精读、细读、仔细读一下某篇、"read X closely", "what exactly does paper X do for Y". Fetches the latest arXiv version with arxiv-to-prompt, reads all of it including the appendix, and updates the project's existing note on the paper. Not for a first-pass summary of a new paper (reading-paper) or a literature search (novelty-check).
---

# Close reading

## Steps

1. **Find what the project already has.** `grep -rl '<arxiv id>' --include='*.md' .` finds an existing note and the notes directory. If that directory has its own rules file (a `CLAUDE.md` next to the notes), read it now.

2. **Look up the latest version**, all papers in one call:

   ```bash
   TOOLS=$(readlink -f "<this skill's dir>/../../tools"); [ -d "$TOOLS" ] || TOOLS="$(cat ~/.aris/repo)/tools"
   python3 "$TOOLS/arxiv_fetch.py" search "id:<id>[,<id>...]" --brief
   ```

   Each paper's line gives the id with its latest `vN`, v1's date and the latest version's date. The script retries when arXiv rate-limits the host; if it still fails, the "Submission history" block of `https://arxiv.org/abs/<id>` lists the versions and their dates.

3. **Fetch the source with arxiv-to-prompt.** `arxiv-to-prompt <id>vN > <scratch>/<Name>.tex` (install with `uv tool install arxiv-to-prompt` if missing).
   - It can exit 0 with a truncated file (a `#1` macro in the preamble stops it at `main.tex`). `python3 "<this skill's dir>/scripts/check_flat.py" <id>vN <scratch>/<Name>.tex` lists every source file whose text is missing (a second template in the archive is noise); if a file of the paper is listed, read the extracted files under `~/.cache/arxiv-to-prompt/<id>vN/` directly.
   - Never use the HTML rendering, the abstract page or a web-fetch summary. Fetch tools summarize with a small model, and HTML loses table cells and footnotes. The details a close reading is for live in tables, footnotes and the appendix.
   - If the project already keeps a `.tex` for the paper, diff it against the fresh one. When the kept one is an older version, replace it and treat the note as stale.
   - Not on arXiv: `pdftotext -layout <pdf> <scratch>/<Name>.txt` and read that file under step 4; open a page with `Read` only where a table or figure came out garbled. Step 4 still holds: every appendix is read, and any part skipped is named in the answer.
   - On preprints.org or mdpi.com, which can answer 403 to `curl`, a headless browser and fetch tools alike: go straight to `curl https://r.jina.ai/https://www.preprints.org/manuscript/<id>/v<N>` for the full text as markdown. It can drop a whole section, so check the section numbers; `-H "X-Return-Format: html"` returns the raw HTML, where the missing one is found by its `id="secN-..."`. Title, authors, version dates and the journal DOI are at `https://api.crossref.org/works/10.20944/preprints<id>.v<N>`. The PDF path is a 404 there, and Europe PMC and OpenAlex have only the abstract. Say in the answer that the web version was read, not the PDF.

4. **Read all of it, appendix included**, in chunks of at most about 500 lines. Write "the paper does not say" only after the appendix, the table and figure captions, and the experimental-setup paragraphs have been read. Text drawn inside figures is not in the `.tex`: when the question turns on a pipeline or architecture figure, run `pdftotext -layout` on that figure's PDF under `~/.cache/arxiv-to-prompt/<id>vN/`.

5. **Answer the question.**
   - Point to where each fact comes from (section, table, figure, equation, appendix) and name the version read (`vN`, date).
   - Mark what you inferred, as opposed to what the paper states.
   - List what the question needs that the paper does not report, such as a baseline's success rate, a threshold's value or a detection delay.

6. **Update the project note**, if the project keeps one, under its rules file.
   - Fix "not stated" claims that the version you read now answers, and add results the note lacks.
   - Record the version read.
   - Save the `.tex` next to the note, under the note's name.
