#!/usr/bin/env python3
"""Cut a LaTeX draft into sentences for /paper-claim-audit, or only the ones an earlier draft does not have.

usage: changed_sentences.py DRAFT_DIR [--since EARLIER_DIR] [--main main.tex] > sentences.tsv

Prints `file:line<TAB>sentence` for the main file and every file it \\input's or \\include's, captions and table rows
included; the counts per file go to stderr. A sentence that only moved, or whose line breaks changed, is not new.
An earlier draft is unpacked with: git -C <paper repo> archive <commit> | tar -x -C <EARLIER_DIR>
"""
import argparse
import re
import sys
from pathlib import Path

COMMENT = re.compile(r"(?<!\\)((?:\\\\)*)%.*")
GONE = "\0"  # stands where a comment was, so that a commented-out line is not read as a paragraph break
INPUT = re.compile(r"\\(?:input|include)\s*\{([^}]+)\}")
END = re.compile(
    r"(?<=[.?!:])(?:[}'])*[\s\0]+(?=[A-Z\\$`(])"  # a sentence ends and the next one starts
    r"|\n[^\S\n]*\n\s*"  # paragraph break
    r"|\\item\b|\\\\(?=\s|\0|$)|\\(?:begin|end)\{[a-z*]+\}"
)
ABBREVIATION = re.compile(r"\b(?:e\.g|i\.e|vs|Fig|Sec|Eq|Tab|al|cf)\.\s*$")


def read(path):
    return COMMENT.sub(r"\1" + GONE, path.read_text(encoding="utf-8", errors="replace"))


def sources(root, main):
    """the files the paper reads, in reading order, relative to root"""
    found = []

    def visit(name):
        if name in found:
            return
        if not (root / name).is_file():
            print(f"# not found, not cut: {root / name}", file=sys.stderr)
            return
        found.append(name)
        for target in INPUT.findall(read(root / name)):
            target = target.strip()
            visit(target if target.endswith(".tex") else target + ".tex")

    visit(main)
    return found


def sentences(path):
    """[(line, sentence on one line)]"""
    text, out, start = read(path), [], 0
    for m in [*END.finditer(text), None]:
        stop = m.start() if m else len(text)
        if m and ABBREVIATION.search(text[start:stop]):
            continue
        piece = text[start:stop]
        lead = len(piece) - len(piece.lstrip(" \t\n" + GONE))
        sentence = " ".join(piece.replace(GONE, " ").split())
        if re.search(r"[A-Za-z]{2}", sentence):
            out.append((text.count("\n", 0, start + lead) + 1, sentence))
        start = m.end() if m else stop
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("draft", type=Path)
    ap.add_argument("--since", type=Path, metavar="EARLIER_DIR", help="leave out sentences this draft already had")
    ap.add_argument("--main", default="main.tex")
    a = ap.parse_args()
    for root in filter(None, (a.draft, a.since)):
        if not (root / a.main).is_file():
            sys.exit(f"{root / a.main} not found; name the main file with --main")
    known = {s for f in sources(a.since, a.main) for _, s in sentences(a.since / f)} if a.since else set()
    cut = total = 0
    for f in sources(a.draft, a.main):
        rows = sentences(a.draft / f)
        new = [(line, s) for line, s in rows if s not in known]
        total, cut = total + len(rows), cut + len(new)
        print(f"# {f}: {len(new)} of {len(rows)} sentences", file=sys.stderr)
        for line, s in new:
            print(f"{f}:{line}\t{s}")
    print(f"# all: {cut} of {total} sentences", file=sys.stderr)


if __name__ == "__main__":
    main()
