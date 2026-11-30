#!/usr/bin/env python3
"""Freeze a posted comment: append its paste text, character count, sha256 and time to posted_<date>/POSTED_COMMENTS.md.

Run when the user reports that a comment went up (references/round2-replies.md § 1). FILE is the canonical
file of that comment (Reviewer_<ID>_response.md, Reply<N>_<ID>.md, Nudge<N>_<ID>.md, Closing_Notes.md,
AC_Note_<ID>.md, General_Response.md). The paste text is what sits between a `<!-- PASTE -->` line and a
`<!-- /PASTE -->` line; a file without the markers is taken whole. A file with several paste regions holds
several comments: each one is frozen as its own entry, or only region N with --part N.

For each comment the script prints its character count (Unicode code points, as a comment box counts them) and
appends an entry to <FILE's directory>/posted_<date>/POSTED_COMMENTS.md: source file, time, title, character
count, full sha256, the note, then the text itself in a fenced block. The record is kept read-only; the script
lifts the permission only while it appends. A comment whose sha256 is already in any posted_*/POSTED_COMMENTS.md
of that directory is not appended again, so a repeated run changes nothing. Posted text never changes: if the
file was edited after posting, the new text is a new comment and gets a new entry.

The title comes from --title, else from a line "Title field: `...`" in FILE above that paste region, else it is
left empty. --count prints the character counts and writes nothing (the limit check before posting). The
script never edits FILE or REBUTTAL_STATE.md.
"""
import argparse
import hashlib
import re
import stat
import sys
from datetime import datetime
from pathlib import Path

REGION = re.compile(r"^<!-- PASTE -->[ \t]*\n(.*?)\n?^<!-- /PASTE -->[ \t]*$", re.S | re.M)
TITLE = re.compile(r"^Title field[^`\n]*`([^`\n]*)`", re.M)
SHA = re.compile(r"sha256 `([0-9a-f]{64})`")


def regions(text):
    """(paste text, title) of each paste region of TEXT, or of TEXT itself (stripped) when it has no markers."""
    found, last = [], 0
    for m in REGION.finditer(text):
        titles = TITLE.findall(text[last:m.start()])
        found.append((m.group(1).strip("\n"), titles[-1] if titles else ""))
        last = m.end()
    if not text.count("<!-- PASTE -->") == text.count("<!-- /PASTE -->") == len(found):
        sys.exit("error: unpaired PASTE marker: each `<!-- PASTE -->` and its `<!-- /PASTE -->` goes on its own "
                 "line, in that order, one pair per comment")
    if found:
        return found, True
    title = TITLE.search(text)
    return [(text.strip(), title.group(1) if title else "")], False


def fence(body):
    longest = max((len(m) for m in re.findall(r"`{3,}", body)), default=2)
    return "`" * max(4, longest + 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", type=Path, help="canonical file of the posted comment")
    ap.add_argument("--date", help="posting date for the directory name, YYYYMMDD (default: today)")
    ap.add_argument("--time", help="posting time as the forum or the user gave it (default: now, local time)")
    ap.add_argument("--title", help="title field of the comment (default: the 'Title field: `...`' line of FILE)")
    ap.add_argument("--note", default="", help="one line: which comment this is, where it was posted, the user's words")
    ap.add_argument("--part", type=int, help="freeze only the N-th paste region (1-based)")
    ap.add_argument("--count", action="store_true", help="print the character counts and write nothing")
    a = ap.parse_args()

    if a.date and not re.fullmatch(r"\d{8}", a.date):
        sys.exit("error: --date is YYYYMMDD")
    text = a.file.read_text(encoding="utf-8")
    bodies, marked = regions(text)
    picked = list(enumerate(bodies, 1))
    if a.part is not None:
        if not 1 <= a.part <= len(bodies):
            sys.exit(f"error: --part {a.part}, but {a.file.name} has {len(bodies)} paste region(s)")
        picked = [picked[a.part - 1]]
    multi = len(bodies) > 1
    where = "paste region" if marked else "whole file (no PASTE markers)"

    if a.count:
        for n, (body, _) in picked:
            label = f"{a.file.name} part {n}/{len(bodies)}" if multi else a.file.name
            print(f"{label}: {len(body)} characters, {where}")
        print("next: compare each count with the venue limit; freeze with this script, without --count, once the user "
              "reports the comment posted")
        return

    now = datetime.now().astimezone()
    date = a.date or now.strftime("%Y%m%d")
    out_dir = a.file.resolve().parent / f"posted_{date}"
    out = out_dir / "POSTED_COMMENTS.md"
    seen = {}
    for prior in sorted(a.file.resolve().parent.glob("posted_*/POSTED_COMMENTS.md")):
        for digest in SHA.findall(prior.read_text(encoding="utf-8")):
            seen.setdefault(digest, prior)
    when = a.time or now.strftime("%Y-%m-%d %H:%M %Z")

    entries = []
    for n, (body, own_title) in picked:
        title = a.title if a.title is not None else own_title
        label = f"{a.file.name} part {n}/{len(bodies)}" if multi else a.file.name
        digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
        if digest in seen:
            rel = seen[digest].relative_to(a.file.resolve().parent)
            print(f"{label}: {len(body)} characters, sha256 {digest[:16]}: already frozen in {rel}, nothing appended")
            continue
        seen[digest] = out
        tick = fence(body)
        entries.append(
            f"## {label} — {when}\n\n"
            f"- source: `{a.file.name}`, {where}{f', part {n} of {len(bodies)}' if multi else ''}\n"
            f"- title field: {f'`{title}`' if title else '(none)'}\n"
            f"- characters: {len(body)}\n"
            f"- sha256 `{digest}`\n"
            + (f"- note: {a.note}\n" if a.note else "")
            + f"\n{tick}markdown\n{body}\n{tick}\n"
        )
        print(f"{label}: {len(body)} characters, sha256 {digest[:16]}: appended to {out.relative_to(a.file.resolve().parent)}")

    if entries:
        out_dir.mkdir(exist_ok=True)
        if out.exists():
            out.chmod(out.stat().st_mode | stat.S_IWUSR)
            head = out.read_text(encoding="utf-8").rstrip("\n") + "\n\n"
        else:
            head = (f"# Posted text, {date[:4]}-{date[4:6]}-{date[6:]} (frozen)\n\n"
                    "Each entry is one comment as handed to the user for posting. Appended by `scripts/freeze_posted.py`; "
                    "never edit an entry.\n\n")
        out.write_text(head + "\n".join(entries), encoding="utf-8")
        out.chmod(out.stat().st_mode & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH))
        print("next: record the posting (time, reviewer, the frozen copy's path) in REBUTTAL_STATE.md, and check every "
              "later reply against the frozen text")
    else:
        print("next: nothing to do; if the text changed after posting, post it as a new comment and freeze that")


if __name__ == "__main__":
    main()
