#!/usr/bin/env python3
"""privacy_check.py — block personal paths and private-repo details from entering this public repo,
or from leaving in a directory that is about to be uploaded somewhere public (--tree).

On this repo it scans only ADDED lines (and commit messages), so existing placeholders such as
`/Users/yourname/...` in upstream docs never trip it.

Two pattern layers:
  1. Generic regexes below — safe to publish (they name no real value).
  2. Private literals — real repo names, directory names, emails, our papers' names, reviewer IDs,
     co-author names. These must NOT be committed, or this file becomes the leak. They are read,
     one per line (`#` comments), from:
       - `$(git rev-parse --git-path info/private-patterns)` of this repo  (local, untracked)
       - the PRIVATE_PATTERNS environment variable           (CI, from a repository secret)
     A plain line is a case-insensitive literal, matched as a whole word where it starts or ends
     with a word character (so a short reviewer ID does not fire inside a longer word). A line starting with
     `re:` is a regular expression, e.g. `re:(?-i:\bNAME\b)` to match a name that is also an
     ordinary word only in capitals.

Hooks: `.pre-commit-config.yaml` runs this on every commit and commit message
(install once per clone: `pre-commit install`).

Usage:
  privacy_check.py --staged             # pre-commit: staged diff
  privacy_check.py --message FILE       # commit-msg: the message being written
  privacy_check.py --range BASE HEAD    # CI: diff + commit messages in BASE..HEAD
  privacy_check.py --tree DIR [--leak REGEX] [--allow REGEX]   # before an upload: everything under DIR

--tree reads every file name, every line of every text file (HTML, SVG and code comments included, base64
payloads cut out), the tags of video files (needs ffprobe) and the EXIF, XMP and comment text of JPEGs, and says
which files it could not read. --leak adds the project's own words, e.g. its run names and hardware. --allow drops
a hit when the whole matched text is a public name: `--allow mybench` still lets a pattern report `mybench-secret`.
Every distinct match is printed with the matched text, so run --tree locally, never in CI. The other modes are the
public repo's gate: they name the rule and never the text, and take no --allow.

A line containing `privacy-ok` is exempt (for lines that must name a category, e.g. a banlist).
Exit 1 on any finding.
"""
from __future__ import annotations

import argparse
import collections
import os
import re
import subprocess
import sys
from pathlib import Path

GENERIC = [
    (r"/home/(?!you|user(?:name)?\b|ubuntu\b|runner\b|me\b|<|\$|\{)[A-Za-z0-9._-]{2,}", "absolute Linux home path"),
    (r"/Users/(?!yourname\b|me\b|username\b|<|\$|\{)[A-Za-z0-9._-]+", "absolute macOS home path"),
    (r"(?:~|\$HOME|\$\{HOME\})/Desktop/(?!Auto-claude-code-research-in-sleep\b)", "local ~/Desktop path"),
    (r"job[- ]?search[- ](?:repo|repository)", "private job-search repo reference"),
    (r"求职仓库", "private job-search repo reference"),
]

SELF = {"tools/privacy_check.py"}
HERE = Path(__file__).resolve().parent
VIDEO = {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi"}
JPEG = {".jpg", ".jpeg"}
PAYLOAD = re.compile(r"data:[\w/+.;=-]*base64,[A-Za-z0-9+/=]+")  # matches any short pattern by chance


def git(*args: str, **kwargs) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True, **kwargs).stdout


def private_literals() -> list[str]:
    lines: list[str] = []
    try:
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}  # a hook's GIT_DIR is relative
        p = HERE / git("rev-parse", "--git-path", "info/private-patterns", cwd=HERE, env=env).strip()
        if p.is_file():
            lines += p.read_text(encoding="utf-8").splitlines()
    except subprocess.CalledProcessError:
        pass
    lines += os.environ.get("PRIVATE_PATTERNS", "").splitlines()
    return [l.strip() for l in lines if l.strip() and not l.strip().startswith("#")]


def build_rules(literals: list[str]) -> list[tuple[re.Pattern, str]]:
    rules = [(re.compile(rx, re.I), why) for rx, why in GENERIC]
    for lit in literals:
        if lit.startswith("re:"):
            rx = lit[3:]
        else:
            rx = re.escape(lit)
            rx = (r"\b" if re.match(r"\w", lit) else "") + rx + (r"\b" if re.search(r"\w$", lit) else "")
        rules.append((re.compile(rx, re.I | re.A), "private literal"))  # re.A: \b also ends a name written against Chinese
    return rules


def added_lines(diff: str):
    """Yield (path, line_no, text) for each added line of a unified diff with -U0."""
    path, line_no = None, 0
    for raw in diff.splitlines():
        if raw.startswith("+++ "):
            path = raw[6:] if raw.startswith("+++ b/") else None
        elif raw.startswith("@@"):
            m = re.search(r"\+(\d+)", raw)
            line_no = int(m.group(1)) if m else 0
        elif raw.startswith("+") and path:
            yield path, line_no, raw[1:]
            line_no += 1


def video_tags(path: Path) -> str:
    return subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format_tags:stream_tags", "-of", "default=nw=1",
                           str(path)], check=True, capture_output=True, text=True, errors="replace").stdout


def jpeg_text(path: Path) -> str:
    """The printable text of the segments before the image data: EXIF and XMP (APP1), IPTC (APP13), comments."""
    data, pos, out = path.read_bytes(), 2, []
    while data[pos:pos + 1] == b"\xff" and data[pos + 1] != 0xDA:
        end = pos + 2 + int.from_bytes(data[pos + 2:pos + 4], "big")
        if data[pos + 1] in (0xE1, 0xED, 0xFE):
            out += re.findall(rb"[\x20-\x7e]{4,}", data[pos + 4:end])
        pos = end
    return b"\n".join(out).decode("ascii")


def tree_items(root: Path, read: collections.Counter, unread: collections.Counter):
    """Yield (where, text) for everything a reader of the uploaded directory could see."""
    if (root / ".git").exists():
        unread["git history with its commit messages"] += 1
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if ".git" in rel.parts:
            continue
        yield f"{rel} (file name)", str(rel)
        if not path.is_file():
            if path.is_symlink():
                unread["link to a directory"] += 1
            continue
        suffix = path.suffix.lower()
        if suffix in VIDEO or suffix in JPEG:
            kind, text = ("video tag", video_tags(path)) if suffix in VIDEO else ("JPEG metadata", jpeg_text(path))
            read[kind] += 1
            yield from ((f"{rel} ({kind})", line) for line in text.splitlines())
            continue
        with path.open("rb") as f:
            if b"\0" in f.read(8192):
                unread[suffix or "no suffix"] += 1
                continue
        read["text"] += 1
        text = PAYLOAD.sub("data:", path.read_text(encoding="utf-8", errors="replace"))
        yield from ((f"{rel}:{n}", line) for n, line in enumerate(text.splitlines(), 1))


def scan(items, rules) -> list[str]:
    hits = []
    for where, text in items:
        if "privacy-ok" in text:
            continue
        for rx, why in rules:
            if rx.search(text):
                # never echo the matched private value back into CI logs
                hits.append(f"{where}: {why}")
                break
    return hits


def scan_tree(items, rules, allow: re.Pattern | None) -> list[str]:
    """Every distinct match on every line, with the matched text: only for a local run."""
    hits = []
    for where, text in items:
        if "privacy-ok" in text:
            continue
        found = dict.fromkeys((why, m.group()) for rx, why in rules for m in rx.finditer(text))
        hits += [f"{where}: {why}: {word}" for why, word in found if not (allow and allow.fullmatch(word))]
    return hits


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--staged", action="store_true")
    g.add_argument("--message")
    g.add_argument("--range", nargs=2, metavar=("BASE", "HEAD"))
    g.add_argument("--tree", type=Path, metavar="DIR", help="every file under DIR, before it is uploaded")
    ap.add_argument("--leak", metavar="REGEX", help="the project's own words, on top of the two pattern layers")
    ap.add_argument("--allow", metavar="REGEX", help="with --tree: public names it may hit, e.g. the paper's own")
    a = ap.parse_args(argv)
    if a.allow and not a.tree:
        ap.error("--allow works only with --tree")
    literals = private_literals()
    rules = build_rules(literals) + ([(re.compile(a.leak, re.I | re.A), "--leak pattern")] if a.leak else [])

    items: list[tuple[str, str]] = []
    if a.tree:
        if not a.tree.is_dir():
            ap.error(f"no directory {a.tree}")
        read, unread = collections.Counter(), collections.Counter()
        hits = scan_tree(tree_items(a.tree, read, unread), rules, re.compile(a.allow, re.I) if a.allow else None)
        for h in hits:
            print(h)
        if not literals:
            print("WARN no private patterns on this machine: only the generic ones" + (" and --leak" if a.leak else ""))
        tally = lambda c: ", ".join(f"{n} {k}" for k, n in sorted(c.items())) or "none"
        print(f"{'FAIL' if hits else 'OK'}: {len(hits)} findings; read: {tally(read)}; "
              f"not read (check by hand): {tally(unread)}")
        return 1 if hits else 0
    if a.message:
        msg = Path(a.message).read_text(encoding="utf-8")
        items += [(f"commit message line {i}", l) for i, l in enumerate(msg.splitlines(), 1) if not l.startswith("#")]
    else:
        diff_args = ["diff", "--cached"] if a.staged else ["diff", a.range[0], a.range[1]]
        diff = git(*diff_args, "-U0", "--no-color", "--no-ext-diff")
        items += [(f"{p}:{n}", t) for p, n, t in added_lines(diff) if p not in SELF]
        if a.range:
            for sha in git("rev-list", f"{a.range[0]}..{a.range[1]}").split():
                for i, l in enumerate(git("log", "-1", "--format=%B", sha).splitlines(), 1):
                    items.append((f"commit {sha[:7]} message line {i}", l))

    hits = scan(items, rules)
    if hits:
        print("privacy_check: personal / private-repo details found (this repo is public):", file=sys.stderr)
        for h in hits:
            print(f"  {h}", file=sys.stderr)
        print("Replace with a placeholder (e.g. <OUT>, ~/path/to/...), or mark an intentional line with `privacy-ok`.",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
