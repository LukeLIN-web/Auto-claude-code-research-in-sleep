#!/usr/bin/env python3
"""Copy a manuscript directory without its authors' notes, for the reviewer.

    python3 strip_notes.py <dir with the entry .tex> <new dir> [--macros alice,bob,reply]

Two kinds of note go from every .tex file of the copy:

- each line that is only a % comment. Lines inside an environment that prints its
  text as it stands (verbatim, lstlisting, minted, and any that the manuscript
  defines with \\lstnewenvironment, \\newtcblisting or \\DefineVerbatimEnvironment)
  stay: a % there is printed;
- each \\name{...} call of --macros, its braces matched. A note that was alone on
  its line takes the line with it, so no paragraph break appears; the macros'
  definitions stay.

The source is only read. Prints what was removed per file. Compile the copy: its
PDF is the one the reviewer gets.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path


VERBATIM = {"verbatim", "verbatim*", "Verbatim", "Verbatim*", "BVerbatim", "LVerbatim",
            "alltt", "lstlisting", "minted", "tcblisting", "filecontents", "filecontents*"}
DEFINED = re.compile(r"\\(?:lstnewenvironment|(?:re)?newtcblisting|(?:New|Renew|Provide|Declare)TCBListing"
                     r"|(?:Define|Recustom)VerbatimEnvironment)\s*(?:\[[^\]]*\]\s*)?\{([^}]+)\}")


def drop_comments(text: str, verbatim: set[str]) -> tuple[str, int]:
    opening = re.compile(r"\\begin\{(%s)\}" % "|".join(map(re.escape, sorted(verbatim))))
    kept, closing, removed = [], None, 0
    for line in re.findall(r"[^\n]*\n|[^\n]+", text):
        if closing is None and line.lstrip().startswith("%"):
            removed += 1
            continue
        kept.append(line)
        if closing is None and (m := opening.search(re.split(r"(?<!\\)%", line)[0])):
            closing, line = "\\end{%s}" % m[1], line[m.end():]
        if closing and closing in line:
            closing = None
    return "".join(kept), removed


def strip(text: str, names: list[str]) -> tuple[str, int]:
    call = re.compile(r"(?<![Cc]ommand)(?<![Cc]ommand\*)\\(?:%s)(?![A-Za-z])\s*(?:\[[^\]]*\]\s*)?\{"
                      % "|".join(map(re.escape, names)))
    kept, pos, removed = [], 0, 0
    for m in call.finditer(text):
        if m.start() < pos:  # a note inside a note that is already gone
            continue
        depth, end = 1, m.end()
        while depth:
            if end >= len(text):
                sys.exit(f"strip_notes: unbalanced braces: {text[m.start():m.start() + 60]!r}")
            if text[end] == "\\":
                end += 1
            elif text[end] in "{}":
                depth += 1 if text[end] == "{" else -1
            end += 1
        kept.append(text[pos:m.start()])
        line = "".join(kept).rpartition("\n")[2]
        if not line.strip() and (rest := re.match(r"[ \t]*\n", text[end:])):
            end += rest.end()
        pos, removed = end, removed + 1
    return "".join(kept) + text[pos:], removed


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", type=Path)
    ap.add_argument("out", type=Path, help="created by this script; must not exist")
    ap.add_argument("--macros", default="", help="comma-separated note macro names, without the backslash")
    args = ap.parse_args()
    names = [name.strip().lstrip("\\") for name in args.macros.split(",") if name.strip()]
    shutil.copytree(args.source, args.out, ignore=shutil.ignore_patterns(".git"))
    verbatim = VERBATIM.union(*(DEFINED.findall(path.read_text(encoding="utf-8", errors="surrogateescape"))
                                for suffix in ("tex", "sty", "cls") for path in args.out.rglob(f"*.{suffix}")))
    for tex in sorted(args.out.rglob("*.tex")):
        text, comments = drop_comments(tex.read_text(encoding="utf-8", errors="surrogateescape"), verbatim)
        text, notes = strip(text, names) if names else (text, 0)
        if comments or notes:
            tex.write_text(text, encoding="utf-8", errors="surrogateescape")
            print(f"{tex}: {comments} comment line(s), {notes} note(s) removed")


if __name__ == "__main__":
    main()
