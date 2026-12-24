#!/usr/bin/env python3
"""Weighted X/Twitter length for each post in a thread file.

Posts are separated by a line containing only `===`. In a thread the `n/N`
suffix is appended before counting; a single post has none. Weights follow X's rules closely enough for drafting:
URLs count 23, characters outside Latin/punctuation ranges (CJK, emoji) count 2.
"""
import re
import sys

URL = re.compile(r"https?://\S+")
LIMIT = 280


def weight(text: str) -> int:
    total = 0
    for chunk in URL.split(text):
        for ch in chunk:
            cp = ord(ch)
            light = cp <= 0x10FF or 0x2000 <= cp <= 0x200D or 0x2010 <= cp <= 0x201F or 0x2032 <= cp <= 0x2037
            total += 1 if light else 2
    return total + 23 * len(URL.findall(text))


def main(path: str) -> int:
    posts = [p.strip() for p in open(path, encoding="utf-8").read().split("\n===\n") if p.strip()]
    worst = 0
    for i, post in enumerate(posts, 1):
        n = weight(f"{post}\n\n{i}/{len(posts)}" if len(posts) > 1 else post)
        worst = max(worst, n)
        print(f"{i}/{len(posts)}  {n:3d}  {'OK' if n <= LIMIT else 'OVER'}")
    return 0 if worst <= LIMIT else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
