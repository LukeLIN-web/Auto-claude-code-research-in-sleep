# /// script
# dependencies = ["pymupdf"]
# ///
"""Print a compiled paper's page count and the page its Conclusion ends on, and write pictures of its pages.

usage: uv run pdf_pages.py <compiled.pdf> [<base.pdf>] [--render 3,7-9,tab:main,changed] [--sheet 14-20]

With a base it also prints the labels whose number changed, and sorts the pages that differ into two kinds: a page
whose text changed has a line, or a table row, that the base has nowhere; one that only moved has none, as after a
float or a cut further up.

--render writes each page asked for as page-N.png beside the PDF, and with `changed` puts the pages that only moved
on one contact sheet, moved.png. --sheet puts a range on one contact sheet, sheet.png. Page numbers are in red. A
change to a drawing alone changes no text: name the figure's label.

A label's page comes from the .aux beside the PDF: the page its hyperref anchor is on, else the page number printed
there, which is not the page's place in a PDF whose appendix counts from 1 again.

The Conclusion is the last heading whose text holds the word; it ends at the next
heading set in the same font and size (References, a statement section, the
appendix), so nothing here depends on a venue's section names. Only body-size
lines count, so a float or a footnote under the text does not move the page.
"""
import argparse
import math
import os
import re

import pymupdf

from check_runts import SIZE_TOL, body_size

PAGE_DPI = 110
SHEET = 2000  # px, the longest side of a contact sheet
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
    """(the pages with a line of text the base has nowhere, the other pages that differ from the base's)."""
    def lines(page):
        """The page's lines, a table's row as one; not the page's number, nor the line numbers of a submission."""
        out = []
        for block in page.get_text("dict", flags=pymupdf.TEXTFLAGS_TEXT)["blocks"]:
            foot = 0
            for ln in block["lines"]:
                text, (_, y0, _, y1) = " ".join("".join(s["text"] for s in ln["spans"]).split()), ln["bbox"]
                if (y0 + y1) / 2 < foot:
                    out[-1] += " " + text
                else:
                    out.append(text)
                    foot = y1
        return [ln for ln in out if not re.fullmatch(r"[\d ]*", ln)]

    new, old = [lines(p) for p in doc], [lines(p) for p in base]
    known = {ln for page in old for ln in page}
    changed = [n for n, page in enumerate(new, 1) if any(ln not in known for ln in page)]
    moved = [n for n, page in enumerate(new, 1) if n not in changed and (n > len(old) or page != old[n - 1])]
    return changed, moved


def numbers(aux):
    """{label: the number it prints}"""
    return dict(re.findall(r"^\\newlabel\{([^}@]+)\}\{\{((?:[^{}]|\{[^{}]*\})*)\}", aux, re.M))


def ranges(pages):
    """[4, 5, 6, 9] -> '4-6, 9'"""
    out = []
    for n in pages:
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return ", ".join(f"{a}-{b}" if b > a else str(a) for a, b in out) or "none"


def label_page(doc, aux, label):
    """The page a \\label stands on, or None when the compile did not write it."""
    line = next((ln for ln in aux.splitlines() if ln.startswith(f"\\newlabel{{{label}}}")), "")
    at = re.match(r"\\newlabel\{[^}]*\}\{\{(?:[^{}]|\{[^{}]*\})*\}\{(\d+)\}", line)
    anchor = re.search(r"\{([^{}]+)\}\{[^{}]*\}\}\s*$", line)
    dest = anchor and doc.resolve_names().get(anchor[1])
    return dest["page"] + 1 if dest else int(at[1]) if at else None


def pages_of(doc, aux, changed, spec):
    """(item, its pages) for each comma-separated item of --render or --sheet."""
    for item in filter(None, (s.strip() for s in spec.split(","))):
        span = re.fullmatch(r"(\d+)(?:-(\d+))?", item)
        if span:
            yield item, [n for n in range(int(span[1]), int(span[2] or span[1]) + 1) if 1 <= n <= len(doc)]
        elif item == "changed":
            yield item, changed
        else:
            yield item, [n for n in [label_page(doc, aux, item)] if n]


def contact_sheet(doc, pages, path, widest):
    """Those pages on one picture at most SHEET px a side, each at most `widest` px wide, its number in red."""
    w, h = doc[0].rect.width, doc[0].rect.height

    def tile(cols):
        return min(widest, SHEET / cols, SHEET / math.ceil(len(pages) / cols) * w / h)

    cols = max(range(1, len(pages) + 1), key=tile)
    with pymupdf.open() as sheet:
        out = sheet.new_page(width=cols * w, height=math.ceil(len(pages) / cols) * h)
        for i, n in enumerate(pages):
            box = pymupdf.Rect(0, 0, w, h) + (i % cols * w, i // cols * h) * 2
            out.show_pdf_page(box, doc, n - 1)
            out.draw_rect(box, color=(0.6, 0.6, 0.6))
            out.insert_text(box.tl + (12, 40), str(n), fontsize=36, color=(0.85, 0, 0))
        out.get_pixmap(matrix=pymupdf.Matrix(tile(cols) / w, tile(cols) / w)).save(path)


def main(pdf, base=None, render="", sheet=""):
    doc, stem = pymupdf.open(pdf), os.path.splitext(pdf)[0]
    aux = open(stem + ".aux", encoding="utf-8", errors="replace").read() if render or sheet or base else ""
    end, changed, moved = conclusion_page(doc), [], []
    print(f"pages: {len(doc)}; " + (f"the Conclusion ends on page {end}" if end else "no Conclusion heading found"))
    if base:
        old = pymupdf.open(base)
        was, now = numbers(open(os.path.splitext(base)[0] + ".aux", encoding="utf-8", errors="replace").read()), numbers(aux)
        ended, (changed, moved) = conclusion_page(old), changed_pages(doc, old)
        print(f"  base: {len(old)}; " + (f"page {ended}" if ended else "no Conclusion heading found"))
        print("  labels renumbered: " + (", ".join(f"{k} {was[k]} -> {n}" for k, n in now.items() if was.get(k, n) != n) or "none"))
        print(f"  pages whose text changed: {ranges(changed)}")
        print(f"  pages that only moved: {ranges(moved)}")
    out, written = os.path.dirname(stem), []
    items = list(pages_of(doc, aux, changed, render))
    for item, pages in items:
        print(f"render {item}: {ranges(pages) if pages or item == 'changed' else 'no such page or label'}")
    for n in sorted({n for _, pages in items for n in pages}):
        written.append(f"page-{n}.png")
        doc[n - 1].get_pixmap(dpi=PAGE_DPI).save(os.path.join(out, written[-1]))
    asked = [n for _, pages in pages_of(doc, aux, changed, sheet) for n in pages]
    for name, pages, widest in (("moved.png", moved if any(item == "changed" for item, _ in items) else [], 400),
                                ("sheet.png", asked, 850)):
        if pages:
            contact_sheet(doc, pages, os.path.join(out, name), widest)
            written.append(f"{name} ({ranges(pages)})")
    if written:
        print("rendered: " + " ".join(written))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf")
    ap.add_argument("base", nargs="?")
    ap.add_argument("--render", metavar="ITEMS", default="")
    ap.add_argument("--sheet", metavar="PAGES", default="")
    a = ap.parse_args()
    main(a.pdf, a.base, a.render, a.sheet)
