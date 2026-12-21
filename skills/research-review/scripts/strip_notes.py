#!/usr/bin/env python3
"""Copy a manuscript directory with its co-author note macros removed, for the reviewer.

    python3 strip_notes.py <dir with the entry .tex> <new dir> --macros alice,bob,reply

Every \\name{...} call is deleted from every .tex file of the copy, its braces
matched; a note that was alone on its line takes the line with it, so no paragraph
break appears. The macros' definitions stay, and the source is only read. Prints
the notes removed per file. Compile the copy: its PDF is the one the reviewer gets.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path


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
    ap.add_argument("--macros", required=True, help="comma-separated note macro names, without the backslash")
    args = ap.parse_args()
    names = [name.strip().lstrip("\\") for name in args.macros.split(",") if name.strip()]
    if not names:
        ap.error("--macros names no macro")
    shutil.copytree(args.source, args.out, ignore=shutil.ignore_patterns(".git"))
    for tex in sorted(args.out.rglob("*.tex")):
        text, removed = strip(tex.read_text(encoding="utf-8", errors="surrogateescape"), names)
        if removed:
            tex.write_text(text, encoding="utf-8", errors="surrogateescape")
            print(f"{tex}: {removed} note(s) removed")


if __name__ == "__main__":
    main()
