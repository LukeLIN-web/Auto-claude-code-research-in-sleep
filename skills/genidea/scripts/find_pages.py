#!/usr/bin/env python3
"""Find a project's todo ledger and its idea, contribution and novelty pages.

    python3 find_pages.py [repo]        # default: the repository of the cwd
    python3 find_pages.py --text <page> # an HTML page as text, comments kept
    python3 find_pages.py --ledger <file> [--added K]

The lookup order lives here and nowhere else: a path the project's root rule
file names comes first (marked `rules`), then every tracked file whose name
matches (marked `tracked`), under docs/ as well as at the repository root.
A page may be Markdown or HTML (a contribution page is often a published HTML page).
One line per page, shortest path first within a kind: kind, path, line count,
bytes, source. A page too long for one tool result also gets the line ranges to
read one per call (for an HTML page, lines of its --text output). A ledger of
many kilobytes gets none: it is read by outline, not whole.

--text drops <style> and <script>, keeps HTML comments (pages put sources
there), puts block elements on their own lines, table cells between " | ",
list items after "- " and headings after "#". A non-HTML page prints as is.

--ledger prints a todo ledger's outline, its headings and open items with line
numbers, each cut so that the whole fits one tool result, then how many parts
the lines added since the last idea2todo commit take. --added K prints part K.
"""
import re
import signal
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

KINDS = ("todo", "idea", "contribution", "novelty")
NAME = re.compile(r"(%s)[^/]*\.(?:md|html)$" % "|".join(KINDS), re.I)
NAMED = re.compile(r"[\w./-]*(?:%s)[\w.-]*\.(?:md|html)" % "|".join(KINDS), re.I)
RULE_FILES = ("CLAUDE.md", "AGENTS.md")
ONE_READ = 28_000  # bytes, not characters (a Chinese one is 3): a tool result over about 30,000 comes back as a 2 KB preview


BLOCK = {"address", "article", "aside", "blockquote", "body", "br", "caption", "dd", "details",
         "div", "dl", "dt", "figcaption", "figure", "footer", "h1", "h2", "h3", "h4", "h5", "h6",
         "header", "hr", "html", "li", "main", "nav", "ol", "p", "pre", "section", "summary",
         "table", "tbody", "thead", "tfoot", "title", "tr", "ul"}
SKIP = {"style", "script", "noscript", "template"}


class PageText(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in SKIP:
            self.skip += 1
        elif tag in BLOCK:
            self.out.append("\n")
            if tag == "li":
                self.out.append("- ")
            elif re.fullmatch(r"h[1-6]", tag):
                self.out.append("#" * int(tag[1]) + " ")
        elif tag in ("td", "th"):
            self.out.append(" | ")

    def handle_endtag(self, tag):
        if tag in SKIP:
            self.skip = max(0, self.skip - 1)
        elif tag in BLOCK:
            self.out.append("\n")

    def handle_startendtag(self, tag, attrs):
        if tag in BLOCK:
            self.out.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)

    def handle_comment(self, data):
        if not self.skip:
            self.out.append("\n<!-- " + " ".join(data.split()) + " -->\n")

    def text(self) -> str:
        lines = (" ".join(line.split()) for line in "".join(self.out).split("\n"))
        return "\n".join(line for line in lines if line) + "\n"


def page_text(path: Path) -> str:
    raw = path.read_text(errors="replace")
    if path.suffix.lower() not in (".html", ".htm"):
        return raw
    parser = PageText()
    parser.feed(raw)
    parser.close()
    return parser.text()


def nbytes(s: str) -> int:
    return len(s.encode())


def ranges(text: str) -> str:
    """Line ranges of at most ONE_READ bytes that cover the text; "" when it fits in one."""
    if nbytes(text) <= ONE_READ:
        return ""
    out, start, size = [], 1, 0
    lines = text.splitlines(keepends=True)
    for n, line in enumerate(lines, 1):
        if size and size + nbytes(line) > ONE_READ:
            out.append((start, n - 1, size))
            start, size = n, 0
        size += nbytes(line)
    out.append((start, len(lines), size))
    return ", ".join(f"{a}-{b}" + (f" ({n} bytes)" if n > ONE_READ else "") for a, b, n in out)


def cut_to_fit(lines: list[str]) -> str:
    """The lines, all cut at the widest column (at most 400) that keeps them within ONE_READ bytes."""
    width = next((w for w in range(400, 40, -20) if sum(nbytes(l[:w]) + 1 for l in lines) <= ONE_READ), 40)
    return "\n".join(l[:width] for l in lines)


def pieces(line: str, limit: int) -> list[str]:
    """The line in order, in pieces of at most `limit` bytes, none cut inside a character."""
    data, out = line.encode(), []
    while len(data) > limit:
        cut = limit
        while data[cut] & 0xC0 == 0x80:
            cut -= 1
        out.append(data[:cut].decode())
        data = data[cut:]
    return out + [data.decode()]


def parts(lines: list[str]) -> list[str]:
    """The lines in order, in parts of at most ONE_READ bytes; a longer line is continued in the next part."""
    out, size = [[]], 0
    for line in lines:
        for piece in pieces(line, ONE_READ - 1):
            if size + nbytes(piece) + 1 > ONE_READ:
                out.append([])
                size = 0
            out[-1].append(piece)
            size += nbytes(piece) + 1
    return ["\n".join(p) for p in out if p]


def ledger(path: Path, k: int | None) -> int:
    def git(*args: str) -> str:
        return subprocess.run(["git", "-C", str(path.parent), *args], capture_output=True, text=True).stdout

    since = git("log", "-i", "--grep=idea2todo", "-1", "--format=%h").strip()
    diff = git("diff", "-U0", since, "HEAD", "--", str(path.resolve())) if since else ""
    added = parts([l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++")])
    if k is not None:
        if not 1 <= k <= len(added):
            print(f"find_pages: --added takes 1 to {len(added)}", file=sys.stderr)
            return 2
        print(added[k - 1])
        return 0
    rows = path.read_text(errors="replace").splitlines()
    print(cut_to_fit([f"{n}:{l}" for n, l in enumerate(rows, 1) if re.match(r"#+ | *- \[ \]", l)]))
    if not since:
        print("no idea2todo commit yet")
    else:
        print(f"added since the last idea2todo commit ({since}): "
              + (f"{len(added)} part(s), one per call: --added 1 to --added {len(added)}" if added else "nothing"))
    return 0


def main() -> int:
    if len(sys.argv) in (3, 5) and sys.argv[1] == "--ledger" and sys.argv[3:4] in ([], ["--added"]):
        return ledger(Path(sys.argv[2]), int(sys.argv[4]) if len(sys.argv) == 5 else None)
    if len(sys.argv) == 3 and sys.argv[1] == "--text":
        sys.stdout.write(page_text(Path(sys.argv[2])))
        return 0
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
        cut = ranges(page_text(root / path)) if kind != "todo" and size else ""
        print(f"{kind}\t{path}\t{lines} lines\t{size} B\t{source}" + (f"\tread: {cut}" if cut else ""))
    return 0


if __name__ == "__main__":
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)  # quiet under `| head`
    sys.exit(main())
