#!/usr/bin/env python3
"""List the scope of a polish: every prose line of the .tex files whose last change is a commit after BASE.

Without BASE, the base is read from git: the newest commit whose message carries a `Paper-Polish: <sha>` trailer
is the previous polish, and <sha> is the head that polish took its scope from. Lines last changed by a commit
with that trailer are the polish's own edits and are never in scope. So the scope is what changed since the
previous polish read the paper: other sessions' pushes during it, and every edit after its report, the ones
made under the user's rulings on that report included. When no commit carries the trailer (the first polish of
a clone since the trailer was introduced) and no BASE is given, it prints no scope, lists the newest commits whose
message mentions polish, and exits 2: run it again with BASE, the last commit the previous polish made (its
step-5 or step-5b commit), or the commit before the draft when the text was never polished. The last line names the trailer for this polish's commits. A prose line is any non-blank, non-comment line that is not a tabular row or only layout
commands; headings, captions and \\item lines count. Output, one row per line: file, line, commit, author, text,
with files in the order the main file inputs them. Delete the rows the polish must not touch (the frozen spans:
the author column helps find a co-author's lines, but an edit made through a shared editor may carry anyone's
name) before passing the file to blind_pack.py.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

INPUT = re.compile(r"\\(?:input|include|subfile)\{([^}]+)\}")
# A line that is only layout commands (\begin, \midrule, \centering, \includegraphics ...) or a tabular row is not
# prose; headings, captions and \item lines are.
LAYOUT = re.compile(r"\s*(?:\\(?!(?:sub)*section|paragraph|caption|item)[a-zA-Z]+\*?(?:\[[^\]]*\]|\([^)]*\)|\{[^{}]*\})*\s*)+")
TABULAR = re.compile(r"(?<!\\)&|\\\\\s*$")


def git(clone, *args):
    return subprocess.run(["git", "-C", str(clone), *args], capture_output=True, text=True, check=True).stdout


def input_order(clone, main):
    """Files reachable from MAIN through \\input/\\include, depth first, in reading order."""
    seen, order = set(), []

    def visit(rel):
        path = clone / rel
        if not (path.suffix == ".tex" and path.exists()):
            path = clone / (rel + ".tex")
        rel = str(path.relative_to(clone))
        if rel in seen or not path.exists():
            return
        seen.add(rel)
        order.append(rel)
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            code = re.sub(r"(?<!\\)%.*$", "", line)
            for target in INPUT.findall(code):
                visit(target.strip())

    visit(main)
    return order


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clone", type=Path)
    ap.add_argument("base", nargs="?")
    ap.add_argument("--main", default="main.tex")
    a = ap.parse_args()
    polished = {}  # commit that carries the trailer -> (scope head it names, date, subject), newest first
    for row in git(a.clone, "log", "--format=%H%x09%(trailers:key=Paper-Polish,valueonly,separator=%x20)%x09%cs%x09%s",
                   "HEAD").split("\n"):
        sha, _, rest = row.partition("\t")
        value, _, rest = rest.partition("\t")
        if value.strip():
            polished[sha] = (value.split()[0], *rest.split("\t", 1))
    if not a.base:
        if not polished:
            found = git(a.clone, "log", "-i", "--grep=polish", "-5", "--format=  %h  %cs  %s", "HEAD").rstrip()
            print("no commit carries a `Paper-Polish: <sha>` trailer (the first polish of this clone since the trailer "
                  "was introduced), so no scope is printed. Run it again as `polish_scope.py CLONE BASE`: BASE is the "
                  "last commit the previous polish made (its step-5 or step-5b commit), or the commit before the draft "
                  "when the text was never polished. Name that BASE in the report.\n"
                  + (f"newest commits whose message mentions polish:\n{found}" if found
                     else "no commit message mentions polish: take the commit before the draft"), file=sys.stderr)
            sys.exit(2)
        sha, (a.base, date, subject) = next(iter(polished.items()))
        print(f"base: {a.base[:7]}, the scope head named by the previous polish's commit {sha[:7]} ({date}, {subject})",
              file=sys.stderr)
    newer = set(git(a.clone, "rev-list", f"{a.base}..HEAD").split()) - set(polished)
    tracked = set(git(a.clone, "ls-files", "*.tex").split())
    for rel in input_order(a.clone, a.main):
        if rel not in tracked or rel == a.main:
            continue
        sha = author = line_no = None
        for row in git(a.clone, "blame", "--line-porcelain", "HEAD", "--", rel).split("\n"):
            m = re.match(r"^([0-9a-f]{40}) \d+ (\d+)", row)
            if m:
                sha, line_no = m[1], int(m[2])
            elif row.startswith("author "):
                author = row[7:]
            elif row.startswith("\t"):
                text = row[1:]
                prose = text.strip() and not text.lstrip().startswith("%") and not TABULAR.search(text) \
                    and not LAYOUT.fullmatch(text)
                if sha in newer and prose:
                    print(f"{rel}\t{line_no}\t{sha[:7]}\t{author}\t{text}")
    head = git(a.clone, "rev-parse", "HEAD").strip()
    print("next (step 0): delete the frozen rows, then blind_pack.py with this file as SCOPE; commit this polish's "
          f"applied edits (steps 5 and 5b) with the trailer line `Paper-Polish: {head}`", file=sys.stderr)


if __name__ == "__main__":
    main()
