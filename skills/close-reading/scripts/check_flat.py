#!/usr/bin/env python3
"""Does the .tex that arxiv-to-prompt wrote hold the text of every file the paper pulls in?

    python3 check_flat.py <id>vN <the .tex>

Prints one line per source file with missing text; no output means nothing is
missing. The source is arxiv-to-prompt's own cache of the same id.
"""
import re
import sys
from pathlib import Path

# Any macro with "input" in its name counts: papers define their own (\inputtable) and \lstinputlisting prints prompts.
INCLUDE = re.compile(r"\\([A-Za-z]*input(?!minted)[A-Za-z]*|include|subfile)\s*(?:\[[^]]*\])?(?:\{([^}]+)\}|\s([^\s{}\\]+))")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def check(path: Path, src: Path, flat: str, seen: set[Path]) -> None:
    if path in seen:
        return
    seen.add(path)
    name = path.relative_to(src)
    text = re.sub(r"(?<!\\)%.*", "", read(path))
    body = [line for line in map(str.strip, text.splitlines()) if len(line) > 30 and not INCLUDE.search(line)]
    lost = [line for line in body if line not in flat]
    if lost:
        print(f"{name}: {len(lost)} of {len(body)} lines missing, e.g. {lost[0][:80]}")
    for macro, braced, bare in INCLUDE.findall(text):
        target = (braced or bare).strip()
        hits = [p.resolve() for base in (src, path.parent) for p in (base / target, base / f"{target}.tex") if p.is_file()]
        hits = [p for p in hits if p.is_relative_to(src)]
        if hits:
            check(hits[0], src, flat, seen)
        elif macro in ("input", "include", "subfile"):
            print(f"{name}: {target} is not in the source")


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src = (Path.home() / ".cache/arxiv-to-prompt" / sys.argv[1]).resolve()
    roots = [p.resolve() for p in sorted(src.rglob("*.tex")) if "\\begin{document}" in read(p)]
    if not roots:
        sys.exit(f"no file with \\begin{{document}} under {src}")
    flat, seen = read(Path(sys.argv[2])), set()
    for root in roots:
        check(root, src, flat, seen)


if __name__ == "__main__":
    main()
