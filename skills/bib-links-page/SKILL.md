---
name: bib-links-page
description: "Publish one page that gives every \\cite key of a LaTeX paper a link to where its BibTeX is copied: Google Scholar for papers with many authors, the arXiv abstract page for the rest, the GitHub repo or model card for software and models. Use when the user says 每个 bib 的链接、bib 链接做个 artifact、参考文献去哪复制、补 bib、缺的引用、\"bib links\", \"where do I copy the bibtex\", or the paper cites keys its .bib does not have. Never writes the .bib: the user pastes the entries. Not for checking existing entries (citation-audit)."
argument-hint: "[path to the paper's main .tex]"
allowed-tools: Bash(*), Read, Write, Edit, Grep, Glob
---

# bib links page

User ruling (2026-12-12): one page, one link per cited key, so the user clicks and copies the BibTeX. A paper with many authors links to Google Scholar, whose BibTeX lists the first ten authors and then `and others`; a paper with few authors links to its arXiv abstract page (`https://arxiv.org/abs/<id>`), where Scholar would give the same list. "Many" is more than ten.

The .bib belongs to the user (citation-audit, "Bibliography is read-only"): this skill writes no entry. The user pastes each entry as copied and renames nothing; the session then changes the paper's `\cite` keys to the names the pasted entries carry (user 2026-12-22, chosen over renaming the entries).

Scholar's direct BibTeX links (`scholar.googleusercontent.com/scholar.bib?...&scisig=...`) are signed per browser session, and Scholar answers scripted clients with a robot page, so none can be generated. A Scholar link is a search on the exact title; the user clicks 「引用」→ BibTeX under the first result. Say so when the user asks for direct `scholar.bib` links.

## Steps

1. **List the keys.** Run `python3 scripts/bib_links.py --tex <main.tex> --sources <sources.json> --list` (the sources file may not exist yet). It follows `\input` and `\include`, reads the .bib files from `\bibliography{}`, and prints every cited key with its status; a key in neither the .bib nor the sources prints as `UNRESOLVED`, with the words before its first citation. The script waits out an arXiv rate limit for up to 200 s, so give it a 5-minute timeout.
2. **Resolve each key** into the sources file, which lives in the paper's repository beside the paper (not in an Overleaf clone, which holds only the paper). Format at the top of the script. Resolve in this order:
   - the key's paper in the project's literature notes, which usually record the arXiv id;
   - the citing sentence, then an arXiv API title search (`search_query=ti:...`);
   - no arXiv version (a journal-only classic, or software whose citation is a paper): `{"scholar": "<exact title>"}`;
   - software or a model with a BibTeX of its own: the page that carries it, a GitHub repo whose `CITATION.cff` exists (GitHub's "Cite this repository") or a model card with a Citation section: `{"url": ...}`;
   - nothing carries a BibTeX (a tool, a model card without a citation): `{"url": <homepage>, "title": ..., "bibtex": "@misc{<key>, ...}"}`, with the author, year and URL from the project's own page or repository metadata, not guessed.
3. **Check every title against its key.** Rerun `--list`: it prints the arXiv title and author count of each id. A title that does not name the key's method or benchmark is read against the project's note on it before the page is built. The run fails while any key is unresolved.
4. **Build the page** with `--out <page.html> --title "<title>"` into the project's HTML folder, under the project's page rules (title prefix, layout checks). Keys already in the .bib go to the last table. A key whose paper the .bib already holds under another name is printed on a `RECITE` line and left off the page: change the `\cite`, not the .bib (see the end). Sources entries the .bib now covers, or whose key the paper no longer cites, are printed on a line that starts with `STALE`: delete them without asking and rebuild, since the .bib is now the record for that key or nothing cites it (user 2026-12-12, on the keys a withdrawn table left uncited: 「不留」).
5. **Publish** the page as an Artifact through the project's publish route, if it has one, and reply with the link and the script's summary line (how many to add, and the keys with a suggested `@misc`, whose author and year the user should look at). A page never published before: the user asking for the links is the go-ahead (`publish.py --new`, where the project uses publish-html). When you started on your own because keys were missing, build and commit the page, and ask once in the reply. If this session cannot publish (no Artifact tool, or an account off the project's list), hand the page in the same turn to one that can: until it is republished the user pastes from the old list.

## After the user has pasted

Pull the paper, then run the script with `--recite`: it prints the match of each cited key, by arXiv id and then by title, the keys no entry matches, and the entries nothing cites (a pasted entry among these matched nothing: find its key by hand). `--recite --apply` rewrites those `\cite` keys in the .tex files. Make the same change in any script that writes the paper's tables, or its next run brings the old key back. Compile, delete the `STALE` sources, then steps 3 to 5. A resolved citation is longer than 「?」, so recheck the page limit.

When the paper gains or loses citations, rerun steps 3 to 5.
