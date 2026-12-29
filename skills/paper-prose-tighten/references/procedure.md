# paper-prose-tighten: the procedure for a whole-paper or whole-section pass

Read this only as the owner of a pass over whole sections or a whole paper; an
editor handed lines or a caption never reads it. The One Test and the class
table are in `SKILL.md`; each class's detail and the full hard stops are in the
sibling files that table names.

`sections/` and `tables/` in the commands below stand for this paper's own section and table
directories; read them off the `\input` lines of `main.tex` (some templates use `sec/`) and
substitute before running, or the globs match nothing.

**Co-author edits (before a pass, and after a mistake).** The web editor's
current version is the record of human edits: run `overleaf_sync.sh --check`
first (`overleaf-sync`); when the local HEAD is ahead of the remote, the remote
version is the human baseline. A paragraph overwritten by mistake is spliced
back from it (`git show <remote HEAD>:<file>`), not the whole file, which would
undo the legitimate cuts; then recompile and check zero Overfull, zero undefined
references and the same page count.

1. **Map every paragraph before reading for style.** Classes 1–3, 5, 6, 8–10, 12 and 14
   are found by grep; class 4 by reading the sentences those hits sit in; class 13 by the per-baseline listing in step 3; classes 7
   and 11, and paragraphs over ~250 words, are found only here. Emit one row per
   paragraph — file, line span, word count, and **one line saying what it
   claims** (add by hand, per row, which claim of the paper that supports):

   ```bash
   python3 - <<'PY'
   import glob, re
   WORD, SPACE = re.compile(r"[A-Za-z][A-Za-z'\-]*"), re.compile(r"\s+")
   for f in sorted(glob.glob('sections/*.tex')):  # numbered names sort into \input order
       print('=' * 8, f)
       lines = open(f, encoding='utf-8').read().split('\n')
       start = None
       for i, l in enumerate(lines + [''], 1):
           if l.strip() and start is None:
               start = i
           elif not l.strip() and start is not None:
               t = SPACE.sub(' ', ' '.join(lines[start - 1:i - 1])).strip()
               print(f"  L{start}-{i - 1}\t{len(WORD.findall(t)):4d}w\t{t[:70]}")
               start = None
   PY
   ```

   Then read the map, not the paper. Three things fall out that no reading pass
   gives you:
   - **A row that supports no claim of the paper** → the One Test at paragraph
     size. The whole paragraph is a cut candidate, not its sentences one by one.
   - **Two rows whose one-line summaries are the same claim** → class 7. This is
     where the largest single cuts are.
   - **Any row over ~250 words** → it is carrying several findings at once.
     Cutting it is not enough; **split it** (see step 5). A 350-word paragraph
     stays unreadable at 250.

   Keep the map with the pass's scratch files and link it in the reply; it is
   also the answer to 「每一段都在讲啥」. Do not wait for the author to pick rows
   (user 2026-12-22).

   When only the appendix (or one section) is in scope, map the main text too:
   a class-7 duplicate is as often appendix-against-body as section-against-section.

2. **Scope** as the Scope paragraph of `SKILL.md` sets it: main text, then appendix; captions only for leakage.

3. **Inventory.** Pull every candidate to a scratch list before editing:

   **Sweep note (class 9).** Count each term separately (the per-term counts are what you
   report), and call GNU grep as `command grep`: in Claude Code's Bash, `grep` is a
   function that runs ugrep with `--ignore-files`, so a recursive grep from a
   parent directory silently skips every gitignored file. Then sweep the copies outside `sections/`:
   figure/table generator strings in `paper/scripts/*.py` and `label` fields in
   `paper/data/*.json` render into the PDF too.

   ```bash
   # numbers-in-prose density, per section
   command grep -o '\$[0-9][0-9,{}.\\]*\$' sections/*.tex | sort | uniq -c | sort -rn | head -40
   # bookkeeping shapes: "N of M", "N:M", "N -> M"
   command grep -nE '[0-9]+ of [0-9]|[0-9]\{?:\}?[0-9]|\\to [0-9]' sections/*.tex
   # class 10 value series: slash-strung readings, and "x on A, y on B, z on C"
   command grep -nE '\$[0-9.]+\$ ?/ ?\$[0-9.]+\$' sections/*.tex | command grep -v '&'
   command grep -nE '(on|at) [A-Z][A-Za-z-]+, \$?[-+0-9]' sections/*.tex | command grep -v '&'
   # class 12 wordy phrases: recall aid only, read every sentence (class 12)
   command grep -niE 'carr(y|ies|ied) out|refer(s|red)? to .* as|for the first time|together with|none of them|loosely worded|in order to|(less|more) often|half and half|has been reported to|are what make' sections/*.tex
   # class 14 exception clauses (captions too: the generator strings, then the rendered tables/*.tex);
   # high recall: a plain contrastive `but` matches too, keep only claims about every member that then take members back
   command grep -niE '\bexcept\b|\ball but\b|\b(every|all|each|any)\b[^.]{0,60}\bbut\b|\bbut (on |for )?[A-Z$\\]|save for|apart from|aside from|with the exception|\bexcluding\b|\bbarring\b' sections/*.tex tables/*.tex
   # class 13: every sentence that compares against one baseline, across all sections
   # (run once per baseline noun; read the list for split sentences and for copies that disagree)
   for b in 'alone' 'frozen' 'kNN-style' 'zero-shot' 'greedy'; do
     echo "== $b"; python3 - "$b" <<'PY'
   import glob, re, sys
   for f in sorted(glob.glob('sections/*.tex')):
       for n, line in enumerate(open(f, encoding='utf-8'), 1):
           if line.lstrip().startswith('%'): continue
           for s in re.split(r'(?<=[.;])\s+', line.strip()):
               if sys.argv[1] in s: print(f"{f}:{n}\t{s[:180]}")
   PY
   done
   # meta-narration stems
   command grep -niE 'we (report|claim|make|state|note|stress|log) (this|it|none|them)|rather than (claim|letting|running|averag)|net (it|this|that) away|averag\w* away|entitled to know|guard(ing)? against|we count it as such' sections/*.tex
   # narrated absences: sentences about things that don't exist
   command grep -niE 'publishes no|has no (row|column|entry)|does not (report|publish|evaluate|include|provide)|no official|not (available|reported) (in|for)' sections/*.tex
   # false pivots: negated-alternative claims (high recall — classify by hand;
   # headers, caption titles, and section titles need an eye pass on top)
   command grep -niE 'rather than|instead of|not reducible|, not |; it is|\bnor is|not by itself|not only|is not|are not' sections/*.tex tables/*.tex
   # artifact provenance / hygiene assurance (sweep tables/ too: it hides in config cells)
   command grep -niE 'without reference to|pre-?specified|pre-?registered stopping|(deployed|released) checkpoint|the run.s endpoint|held-out (accuracy|acc) is flat|chosen by (benchmark|evaluation)|frozen (evaluation |)subset|seed' sections/*.tex tables/*.tex
   # process vocabulary (class 9) -- count each term separately (the sweep note above)
   for t in preregistered pre-registered pre-specified prespecified \
            "criteria frozen" "frozen before" "frozen margin" \
            "frozen evaluation" "stopping rule" "kill gate" "acceptance gate"; do
     n=$(command grep -ric -- "$t" sections/*.tex tables/*.tex 2>/dev/null | awk -F: '{s+=$NF} END{print s+0}')
     [ "$n" != 0 ] && printf '%4s  %s\n' "$n" "$t"
   done
   ```

4. **Classify, don't rewrite yet.** Tag each hit cut / keep / rewrite, and beside
   every keep write the claim it supports; a keep with no claim beside it is a
   cut. The
   temptation is to rewrite a bloated sentence into a slightly less bloated one;
   most hits should be **whole-clause deletions**. On a paper whose claims are
   already settled, expect most hits to be keeps — in practice ~80% of
   absence-pattern hits are load-bearing protocol scope. A low cut count is the
   test working, not failing.

5. **Edit.** Prefer deleting a clause over restructuring a sentence — the fewer
   words that move, the smaller the chance of shifting a claim. The one
   restructuring worth doing is the **paragraph split** step 1 flagged: find the
   findings inside the over-long paragraph, give each its own paragraph with its
   own topic sentence, and cut in the process. Splitting without cutting is
   still a win; the reader can now see where each finding starts.

6. **Verify the claim set is unchanged.** For each edited paragraph, state in
   one line what it claimed before and after. Any difference is a bug, not a
   tightening. Re-check every hard stop (`hard-stops.md`). Then re-grep the labels you
   dropped a `\ref` to — a deleted paragraph can be the only citer of an
   appendix section.

   When paragraphs were rewritten and not only cut, list every sentence the old
   text does not have, and read each against the old paragraph. Merging two
   sentences is where a claim grows: an `only` or an `all` nobody measured, a
   condition that applied to one system now covering three, `misses` for
   `mostly misses`.

   The script's last list is for every pass, a pure cut too: the old result
   sentences the new text no longer has. For each, name the new sentence that
   carries it, or name it in the reply as cut.

   ```bash
   python3 - <base commit> sections/*.tex <<'PY'
   import re, subprocess, sys
   base, files = sys.argv[1], sys.argv[2:]
   old = ' '.join(subprocess.run(['git', 'show', *(f'{base}:./{f}' for f in files)], capture_output=True, text=True, check=True).stdout.split())
   new = ' '.join(' '.join(open(f, encoding='utf-8').read() for f in files).split())
   numbers = lambda t: set(re.findall(r'\d[\d,.]*\d|\d', t))
   sentences = lambda t: re.split(r'(?<=[.:?]) (?=[A-Z\\$])', t)
   print('numbers the old text lacks:', sorted(numbers(new) - numbers(old)))
   before, after = set(sentences(old)), set(sentences(new))
   print('sentences the old text lacks:', *('- ' + s for s in sentences(new) if s not in before), sep='\n')
   result = re.compile('significant|outperform|against')
   print('result sentences the new text lacks:', *('- ' + s for s in sentences(old) if s not in after and result.search(s)), sep='\n')
   PY
   ```

7. **Compile** and report the size change (words or lines per section), plus a
   list of anything you deliberately left because cutting it would have
   loosened a claim.

## A draft that is too long

For 「为啥这么多页」「删减和论点无关的东西」 (user 2026-12-25). The request covers whole
blocks and floats as well as sentences.

1. **Say where the pages are first.** Count pages per section and per appendix,
   and words per page (`pdftotext -f N -l N`). A run of pages with few words is a
   queue of floats: merging or dropping floats shortens it, cutting sentences
   does not.
2. **Put the One Test to blocks before sentences**, the appendix first. Blocks
   that usually fail it:
   - A system, deployment or variant that is not the evaluated method and that
     neither the abstract nor a contribution uses. Grep first for what rests on
     it elsewhere (a number, the reason for a constant), and keep the source of
     each or cut both.
   - A table of when each choice or comparison was made. It is a disclosure, so
     it shrinks and never goes: one paragraph names what was fixed before the
     results and tells the reader to assume the rest came after them.
   - Several small tables with the same columns, often runs with no detected
     gain: one table with a block for each. Every result stays.
   - A table whose cells the paragraph beside it already says; a prompt that the
     supplementary material ships (say so where it stood).
3. **Commit each block that goes whole by itself**, so the user can have it back
   from one commit. If it was the paper's only evidence of some kind (the only
   real deployment, say), the reply opens with it and lists the numbers that left
   the paper.
4. **Follow a dropped or merged table outside the draft**: its generator, caption
   and tests, the code package that recomputes it, and every page that quotes a
   table number, since later tables and appendices are renumbered.

## Re-runs

Classes 7 and 13 need a re-run after any round of section rewriting or a
changed result, because rewriting creates them fresh: tightening §4 to point at
a table leaves the intro bullet that pre-plays §4 untouched, and a result added
to §4 leaves the conclusion's copy of the list one item short. Re-emit the
paragraph map (step 1), diff the one-line summaries,
and re-run the class-13 per-baseline listing (step 3).
