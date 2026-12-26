# /// script
# dependencies = ["pymupdf"]
# ///
"""Print a compiled paper's page count and the page its Conclusion ends on.

usage: uv run pdf_pages.py <compiled.pdf> [<base.pdf>]        with a base, also the pages whose text changed
       ... --render 3,7-9,tab:main,changed                    only the page numbers each of these stands for

A label's page comes from the .aux beside the PDF: the page its hyperref anchor is on, else the page number printed
there, which is not the page's place in a PDF whose appendix counts from 1 again.

The Conclusion is the last heading whose text holds the word; it ends at the next
heading set in the same font and size (References, a statement section, the
appendix), so nothing here depends on a venue's section names. Only body-size
lines count, so a float or a footnote under the text does not move the page.
"""
import argparse
import os
import re

import pymupdf

from check_runts import SIZE_TOL, body_size

CONCLUSION = re.compile(r"^((\d+|[IVX]+)\.?\s*)?(\w+ and )?(conclusions?|concluding remarks)\b.{0,40}$", re.I)


def lines_of(doc):
    """(page, block, font, size, text) for every line, in the order the PDF draws them: column by column."""
    for pno, page in enumerate(doc, 1):
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                spans = [s for s in line["spans"] if s["text"].strip()]
                if spans:
                    main = max(spans, key=lambda s: len(s["text"]))
                    yield pno, block["number"], main["font"], main["size"], "".join(s["text"] for s in spans).strip()


def conclusion_page(doc):
    """The page the Conclusion ends on, or None when no heading carries the word."""
    body, lines = body_size(doc), list(lines_of(doc))
    text_font = max({ln[2] for ln in lines}, key=lambda f: sum(len(ln[4]) for ln in lines if ln[2] == f))
    heads = [i for i, (_, _, font, size, text) in enumerate(lines)
             if CONCLUSION.match(text) and (font != text_font or size > body + SIZE_TOL)]
    if not heads:
        return None
    page, block, font, size, _ = lines[heads[-1]]
    end = page
    for pno, blk, f, s, text in lines[heads[-1] + 1:]:
        if f == font and abs(s - size) <= SIZE_TOL and (pno, blk) != (page, block):
            break
        if abs(s - body) <= SIZE_TOL and not text.isdigit():
            end = pno
    return end


def changed_pages(doc, base):
    text = [[" ".join(p.get_text().split()) for p in d] for d in (doc, base)]
    return [i + 1 for i, t in enumerate(text[0]) if i >= len(text[1]) or t != text[1][i]]


def label_page(doc, aux, label):
    """The page a \\label stands on, or None when the compile did not write it."""
    line = next((ln for ln in aux.splitlines() if ln.startswith(f"\\newlabel{{{label}}}")), "")
    at = re.match(r"\\newlabel\{[^}]*\}\{\{(?:[^{}]|\{[^{}]*\})*\}\{(\d+)\}", line)
    anchor = re.search(r"\{([^{}]+)\}\{[^{}]*\}\}\s*$", line)
    dest = anchor and doc.resolve_names().get(anchor[1])
    return dest["page"] + 1 if dest else int(at[1]) if at else None


def render_pages(doc, base, aux, spec):
    """(item, its pages) for each comma-separated item of --render."""
    for item in filter(None, (s.strip() for s in spec.split(","))):
        span = re.fullmatch(r"(\d+)(?:-(\d+))?", item)
        if span:
            yield item, [n for n in range(int(span[1]), int(span[2] or span[1]) + 1) if 1 <= n <= len(doc)]
        elif item == "changed":
            yield item, changed_pages(doc, base)
        else:
            yield item, [n for n in [label_page(doc, aux, item)] if n]


def main(pdf, base=None, render=None):
    doc = pymupdf.open(pdf)
    if render:
        aux = open(os.path.splitext(pdf)[0] + ".aux", encoding="utf-8", errors="replace").read()
        for item, pages in render_pages(doc, base and pymupdf.open(base), aux, render):
            print(f"{item}: " + (" ".join(map(str, pages)) or "no such page or label"))
        return
    end = conclusion_page(doc)
    print(f"pages: {len(doc)}; " + (f"the Conclusion ends on page {end}" if end else "no Conclusion heading found"))
    if base:
        old = pymupdf.open(base)
        was = conclusion_page(old)
        print(f"  base: {len(old)}; " + (f"page {was}" if was else "no Conclusion heading found"))
        print("  pages whose text changed: " + (", ".join(map(str, changed_pages(doc, old))) or "none"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf")
    ap.add_argument("base", nargs="?")
    ap.add_argument("--render", metavar="ITEMS")
    a = ap.parse_args()
    main(a.pdf, a.base, a.render)
