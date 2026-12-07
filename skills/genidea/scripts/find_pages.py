#!/usr/bin/env python3
"""Find a project's todo ledger and its idea, contribution and novelty pages.

    python3 find_pages.py [repo]        # default: the repository of the cwd

The lookup order lives here and nowhere else: a path the project's root rule
file names comes first (marked `rules`), then every tracked file whose name
matches (marked `tracked`), under docs/ as well as at the repository root.
A page may be Markdown or HTML (a contribution page is often a published HTML page).
One line per page, shortest path first within a kind: kind, path, line count,
bytes, source. A ledger of many kilobytes is read by outline, not whole.
"""
import re
import subprocess
import sys
from pathlib import Path

KINDS = ("todo", "idea", "contribution", "novelty")
NAME = re.compile(r"(%s)[^/]*\.(?:md|html)$" % "|".join(KINDS), re.I)
NAMED = re.compile(r"[\w./-]*(?:%s)[\w.-]*\.(?:md|html)" % "|".join(KINDS), re.I)
RULE_FILES = ("CLAUDE.md", "AGENTS.md")


def main() -> int:
    start = sys.argv[1] if len(sys.argv) > 1 else "."
    top = subprocess.run(["git", "-C", start, "rev-parse", "--show-toplevel"],
                         capture_output=True, text=True)
    if top.returncode:
        print(f"find_pages: {start} is not inside a git repository", file=sys.stderr)
        return 2
    root = Path(top.stdout.strip())
    found: dict[str, str] = {}
    for rule in RULE_FILES:
        f = root / rule
        if f.is_file():
            for path in NAMED.findall(f.read_text(errors="replace")):
                path = path.lstrip("./")
                if (root / path).is_file() and NAME.search(path):
                    found.setdefault(path, "rules")
    tracked = subprocess.run(["git", "-C", str(root), "ls-files"],
                             capture_output=True, text=True).stdout.splitlines()
    for path in tracked:
        if NAME.search(path):
            found.setdefault(path, "tracked")
    if not found:
        print("find_pages: no todo, idea, contribution or novelty page; "
              "the project's rule file names none and no tracked file matches", file=sys.stderr)
        return 1
    rows = []
    for path, source in found.items():
        data = (root / path).read_bytes() if (root / path).is_file() else b""
        kind = NAME.search(path).group(1).lower()
        rows.append((KINDS.index(kind), source != "rules", len(path), path, kind, data.count(b"\n"), len(data), source))
    for _, _, _, path, kind, lines, size, source in sorted(rows):
        print(f"{kind}\t{path}\t{lines} lines\t{size} B\t{source}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
