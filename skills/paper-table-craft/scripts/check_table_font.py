# /// script
# requires-python = ">=3.9"
# dependencies = ["pymupdf"]
# ///
"""Measure the printed type size of every table in a compiled paper, or of its figures.

usage: uv run check_table_font.py <compiled.pdf> [--pages 5,14-17] [--table tab:main|3|G.1 ...]
                                  [--figure fig:overview|2 ... | --figures] [--aux main.aux] [--floor 7.5]

(uv installs pymupdf from the block above; a python that already has it can run the file directly.)

Prints one line per table: its number, page, body size (the size most of its
characters are set in) and smallest size, then a `body sizes differ` line when
the tables are not all set in one size. The last line is the verdict, `OK: ...`
or `FAIL: ...`, so it survives a `| tail`. Exit 1 when a table's smallest size
is under the floor (7.5 pt), the body sizes differ, a table cannot be measured,
or a requested table is not found.

A table is found by its caption ("Table 3." / "Table G.1:" opening a text
block) and its horizontal rules: the rules of one tabular share their left and
right ends, and the group of them nearest the caption (below it, or above it
for a caption set below; groups beside it are its subtables) bounds the table.
Every character inside those bounds counts, except sub- and superscripts
(raised or lowered against the largest span of their line, or flagged
superscript by the PDF) and lone marks such as `*`, `†`, `◦`: those
legitimately print near 6 pt. Notes set under the bottom rule are outside the
bounds. A table with no horizontal rules is reported as not measured.

--figure measures a figure on the page it is printed on, whatever drew it
(TikZ, pgfplots, an included PDF): the text above its "Figure N." caption, up to
the paragraph, caption or table before it. It prints the smallest and largest
size, sub- and superscripts and lone marks left out as above, and fails under
the floor, after a line that names the usual causes. Type inside a raster image,
or drawn as outlines, cannot be read: the line says when the figure holds images. --figures measures every
figure, and one without readable type (a photo, a render) then passes with a line that says so. With --figure or
--figures alone no table is measured.

--table and --figure take a printed number (`3`, `G.1`) or a `\\label`
(`tab:main`), which is resolved through the .aux written next to the PDF (or
--aux). --pages counts PDF pages from 1.
"""
import argparse
import collections
import re
import sys
from pathlib import Path

import pymupdf

CAPTION = re.compile(r"^(Table|Figure|Fig\.)\s+([A-Z]?\.?\d+(?:\.\d+)*)\s*[.:]")
SUBCAPTION = re.compile(r"^\([a-z]\)")
MARKS = set("*∗†‡§¶◦°•⋆⋄♯♭✓✗×")
RULE_MIN = 20.0   # pt; shorter horizontal strokes are underlines, cmidrule pieces, glyph parts
END_TOL = 1.0     # pt; rules of one tabular share their ends to within this
NEAR = 40.0       # pt; how far a table's first rule may sit from its caption
CAPTION_GAP = 3.0  # pt; a text block this close below a caption block continues it


def parse_pages(spec, n):
    pages = set()
    for part in spec.split(","):
        a, _, b = part.partition("-")
        pages.update(range(int(a), int(b or a) + 1))
    return sorted(p for p in pages if 1 <= p <= n)


def label_numbers(aux):
    """\\newlabel{tab:x}{{3}{5}...} -> {'tab:x': '3'}"""
    out = {}
    for m in re.finditer(r"\\newlabel\{([^}]*)\}\{\{([^{}]*)\}", aux.read_text(errors="replace")):
        out[m.group(1)] = m.group(2).strip()
    return out


def horizontal_rules(page):
    rules = []
    for d in page.get_drawings():
        for it in d["items"]:
            if it[0] == "l":
                p, q = it[1], it[2]
                if abs(p.y - q.y) < 0.3 and abs(p.x - q.x) >= RULE_MIN:
                    rules.append((min(p.x, q.x), max(p.x, q.x), (p.y + q.y) / 2))
            elif it[0] == "re":
                r = it[1]
                if r.height < 1.5 and r.width >= RULE_MIN:
                    rules.append((r.x0, r.x1, (r.y0 + r.y1) / 2))
    return rules


def captions(blocks):
    """(kind, number, bbox) for each block whose first line opens a caption.

    A caption the PDF splits into several text blocks (a bold takeaway, then the
    legend) is grown over the blocks that continue it: each starts within
    CAPTION_GAP below the last and spans most of its width.
    """
    texts = [pymupdf.Rect(b["bbox"]) for b in blocks if b.get("type") == 0 and b["lines"]]
    out = []
    for b in blocks:
        if b.get("type") != 0 or not b["lines"]:
            continue
        m = CAPTION.match("".join(s["text"] for s in b["lines"][0]["spans"]).strip())
        if m:
            cap = pymupdf.Rect(b["bbox"])
            grown = True
            while grown:
                grown = False
                for r in texts:
                    if (0 <= r.y0 - cap.y1 <= CAPTION_GAP
                            and min(r.x1, cap.x1) - max(r.x0, cap.x0) > 0.5 * min(r.width, cap.width)):
                        cap.y1, grown = r.y1, True
            out.append((m.group(1), m.group(2), cap))
    return out


def rule_groups(rules, caps):
    """Rules sharing both ends form one tabular; a caption between two of them splits it."""
    groups = []
    for x0, x1, y in sorted(rules, key=lambda r: r[2]):
        for g in groups:
            if abs(g["x0"] - x0) <= END_TOL and abs(g["x1"] - x1) <= END_TOL:
                split = any(c[2].y0 > g["ys"][-1] and c[2].y1 < y and c[2].x0 < x1 and c[2].x1 > x0
                            for c in caps)
                if not split:
                    g["ys"].append(y)
                    break
        else:
            groups.append({"x0": x0, "x1": x1, "ys": [y]})
    return [pymupdf.Rect(g["x0"], g["ys"][0], g["x1"], g["ys"][-1]) for g in groups if len(g["ys"]) >= 2]


def table_bounds(cap, groups, blocks, mid):
    """The rule groups of the table a caption names: the nearest below it, else above.

    A caption that crosses the page middle heads a full-width float; one that
    does not keeps to its column. A group further than NEAR from the caption
    still belongs to it when only subcaptions ("(a) ...") sit in between.
    Groups beside the nearest one (overlapping it vertically) are its
    side-by-side subtables.
    """
    if cap.x0 < mid < cap.x1:
        column = groups
    elif cap.x1 <= mid:
        column = [g for g in groups if g.x1 <= mid + 3]
    else:
        column = [g for g in groups if g.x0 >= mid - 3]
    texts = [(pymupdf.Rect(b["bbox"]), "".join(s["text"] for s in b["lines"][0]["spans"]).strip())
             for b in blocks if b.get("type") == 0 and b["lines"]]

    def reaches(g, top, bottom):
        if bottom - top <= NEAR:
            return True
        between = [t for r, t in texts if r.y0 >= top - 1 and r.y1 <= bottom + 1
                   and min(r.x1, g.x1) > max(r.x0, g.x0)]
        return bottom - top <= 4 * NEAR and all(SUBCAPTION.match(t) for t in between)

    below = [g for g in column if g.y0 >= cap.y1 - 1 and reaches(g, cap.y1, g.y0)]
    above = [g for g in column if g.y1 <= cap.y0 + 1 and reaches(g, g.y1, cap.y0)]
    for cands, gap in ((below, lambda g: g.y0 - cap.y1), (above, lambda g: cap.y0 - g.y1)):
        if cands:
            near = min(cands, key=gap)
            return [g for g in cands if g.y0 <= near.y1 and g.y1 >= near.y0]
    return []


def sizes_in(blocks, bounds):
    """(size, text) of every span inside the bounds that is not a script or a lone mark.

    A script is a span set smaller than a neighbour it touches vertically, on
    another baseline: a sub- or superscript, a fraction's numerator or
    denominator, a limit under a sum.
    """
    spans = []
    for b in blocks:
        if b.get("type") != 0:
            continue
        for line in b["lines"]:
            for s in line["spans"]:
                r = pymupdf.Rect(s["bbox"])
                c = (r.tl + r.br) / 2
                if s["text"].strip() and any(pymupdf.Rect(g.x0 - 3, g.y0 - 1, g.x1 + 3, g.y1 + 1).contains(c)
                                             for g in bounds):
                    spans.append((r, s))

    def script(r, s):
        if s["flags"] & 1 or set(s["text"].strip()) <= MARKS:
            return True
        for r2, s2 in spans:
            if (s2["size"] >= s["size"] + 1 and abs(s2["origin"][1] - s["origin"][1]) > 0.5
                    and min(r.y1, r2.y1) > max(r.y0, r2.y0)
                    and max(r2.x0 - r.x1, r.x0 - r2.x1) < 1.5 * s2["size"]):
                return True
        return False

    return [(s["size"], s["text"].strip()) for r, s in spans if not script(r, s)]


def prose_blocks(doc):
    """{page number: rects of its body paragraphs}: blocks in the document's commonest type size with two or more
    lines about as wide as the page's commonest line (an appendix may have one column after a body of two), and no
    box drawn around them (a figure's own text panel).
    The first page's title lines, 3 pt or more above that size, count too."""
    pages = {n: [b for b in page.get_text("dict")["blocks"] if b.get("type") == 0 and b["lines"]]
             for n, page in enumerate(doc, 1)}
    size, width = collections.Counter(), {n: collections.Counter() for n in pages}
    for n, blocks in pages.items():
        for line in (l for b in blocks for l in b["lines"]):
            for s in line["spans"]:
                size[round(s["size"])] += len(s["text"])
            w = round(line["bbox"][2] - line["bbox"][0])
            if w > 150:
                width[n][w] += 1
    if not any(width.values()):
        return {n: [] for n in pages}
    body = size.most_common(1)[0][0]
    out = {}
    for n, blocks in pages.items():
        measure = max(width[n], key=width[n].get, default=float("inf"))
        boxes = [d["rect"] for d in doc[n - 1].get_drawings()]
        out[n] = [r for b in blocks for r in [pymupdf.Rect(b["bbox"])]
                  if sum(l["bbox"][2] - l["bbox"][0] > 0.9 * measure for l in b["lines"]) >= 2
                  and round(b["lines"][0]["spans"][0]["size"]) == body
                  and not any(box.contains(r) for box in boxes)]
    out[1] += [pymupdf.Rect(l["bbox"]) for b in pages[1] for l in b["lines"] if l["spans"][0]["size"] >= body + 3]
    return out


def figure_bounds(cap, caps, tables, prose, area, mid):
    """The rectangle a figure's drawing occupies: from its caption up to the caption, table or paragraph above.

    Its sides are the text area's, the column's when the caption keeps to one column, and halfway to the caption
    of a float set beside it.
    """
    def over(r):
        return min(r.x1, cap.x1) > max(r.x0, cap.x0) and r.y1 <= cap.y0 + 1

    top = max([r.y1 for r in [c[2] for c in caps] + tables + prose if over(r)] + [area.y0 - 3])
    left = mid if cap.x0 >= mid else area.x0
    right = mid if cap.x1 <= mid else area.x1
    for _, _, c in caps:
        if c.y1 > top and c.y0 < cap.y1:
            if c.x0 >= cap.x1:
                right = min(right, (cap.x1 + c.x0) / 2)
            elif c.x1 <= cap.x0:
                left = max(left, (c.x1 + cap.x0) / 2)
    return pymupdf.Rect(left, top + 1, right, cap.y0)


def measure_tables(doc, pages, want, floor, where):
    """Print a line per table; return whether all pass, and what the verdict line says of them."""
    rows, found, bad = [], set(), False
    for pno in pages:
        page = doc[pno - 1]
        blocks = page.get_text("dict")["blocks"]
        caps = captions(blocks)
        groups = rule_groups(horizontal_rules(page), caps)
        for kind, num, cap in caps:
            if kind != "Table" or (want and num not in want) or num in found:
                continue
            found.add(num)
            bounds = table_bounds(cap, groups, blocks, page.rect.width / 2)
            sizes = sizes_in(blocks, bounds) if bounds else []
            if not sizes:
                bad = True
                print(f"Table {num:<5} p.{pno:<3} not measured: no horizontal rules next to its caption")
                continue
            chars = collections.Counter()
            for size, text in sizes:
                chars[round(size, 1)] += len(text)
            body = chars.most_common(1)[0][0]
            low, text = min(sizes)
            flag = ""
            if low < floor:
                bad, flag = True, f"  UNDER {floor} pt: {text[:40]!r}"
            rows.append((num, body))
            print(f"Table {num:<5} p.{pno:<3} body {body:4.1f} pt  min {low:4.1f} pt{flag}")

    missing = sorted(want - found)
    for num in missing:
        print(f"Table {num}: caption not found{where}")
    by_body = collections.defaultdict(list)
    for num, body in rows:
        by_body[body].append(num)
    if len(by_body) > 1:
        print("body sizes differ: " + "; ".join(f"{b:.1f} pt ({', '.join(n)})" for b, n in sorted(by_body.items())))
    if bad or missing or len(by_body) > 1:
        return False, f"{len(rows)} of {len(found) + len(missing)} tables measured"
    if not rows:
        print("no table captions found")
        return True, ""
    return True, f"{len(rows)} tables, body {rows[0][1]:.1f} pt"


WHY_SMALL = ("why so small: an included PDF is scaled by its include width over its own width, so look for a "
             "minipage or column include, savefig bbox=\"tight\", a literal fontsize= in the script; type LaTeX sets "
             "has a size command, a \\resizebox, or a size its font lacks ('substituted' in the .log)")


def measure_figures(doc, pages, want, floor, where):
    """Print a line per figure in want, or per figure of the pages when want is None; return whether all pass, and
    what the verdict line says of them."""
    prose = prose_blocks(doc)
    paragraphs = [r for rects in prose.values() for r in rects]
    ends, found, bad, small_type = [], set(), False, False
    for pno in pages:
        page = doc[pno - 1]
        blocks = page.get_text("dict")["blocks"]
        caps = captions(blocks)
        mid = page.rect.width / 2
        groups = rule_groups(horizontal_rules(page), caps)
        tables = [g for kind, _, cap in caps if kind == "Table" for g in table_bounds(cap, groups, blocks, mid)]
        images = [pymupdf.Rect(i["bbox"]) for i in page.get_image_info()]
        area = pymupdf.Rect(paragraphs[0]) if paragraphs else page.rect
        for r in paragraphs:
            area |= r
        for kind, num, cap in caps:
            if kind == "Table" or (want is not None and num not in want) or num in found:
                continue
            found.add(num)
            box = figure_bounds(cap, caps, tables, prose[pno], area, mid)
            sizes = sizes_in(blocks, [box])
            inside = sum(box.intersects(r) for r in images)
            note = f"  (type inside its {inside} images not read)" if inside else ""
            if not sizes:
                bad = bad or want is not None
                print(f"Figure {num:<4} p.{pno:<3} not measured: no text above its caption{note}")
                continue
            (low, small), (high, large) = min(sizes), max(sizes)
            ends += [low, high]
            flag = ""
            if round(low, 1) < floor:
                bad, small_type, flag = True, True, f"  UNDER {floor} pt"
            print(f"Figure {num:<4} p.{pno:<3} min {low:4.1f} pt {small[:30]!r}  max {high:4.1f} pt {large[:30]!r}"
                  + flag + note)

    missing = sorted((want or set()) - found)
    for num in missing:
        print(f"Figure {num}: caption not found{where}")
    if small_type:
        print(WHY_SMALL)
    measured, asked = len(ends) // 2, len(found) + len(missing)
    if bad or missing:
        return False, f"{measured} of {asked} figures measured"
    return True, (f"{measured} figures" if measured == asked else f"{measured} of {asked} figures measured") + (
        f", type {min(ends):.1f} to {max(ends):.1f} pt" if ends else "")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("pdf")
    ap.add_argument("--pages", help="PDF pages to read, e.g. 5,14-17 (default: all)")
    ap.add_argument("--table", action="append", default=[], help="printed number or \\label; repeatable")
    ap.add_argument("--figure", action="append", default=[], help="printed number or \\label; repeatable")
    ap.add_argument("--figures", action="store_true", help="every figure")
    ap.add_argument("--aux", help="the .aux that resolves labels (default: next to the PDF)")
    ap.add_argument("--floor", type=float, default=7.5)
    a = ap.parse_args()

    doc = pymupdf.open(a.pdf)
    aux = Path(a.aux) if a.aux else Path(a.pdf).with_suffix(".aux")
    labels = label_numbers(aux) if (a.table or a.figure) and aux.is_file() else {}
    for t in a.table + a.figure:
        if ":" in t and t not in labels:
            sys.exit(f"{t}: no such \\label in {aux}")
    pages = parse_pages(a.pages, len(doc)) if a.pages else range(1, len(doc) + 1)
    where = " on the pages read" if a.pages else ""

    results = []
    if a.table or not (a.figure or a.figures):
        results.append(measure_tables(doc, pages, {labels.get(t, t) for t in a.table}, a.floor, where))
    if a.figure or a.figures:
        want = None if a.figures else {labels.get(t, t) for t in a.figure}
        results.append(measure_figures(doc, pages, want, a.floor, where))
    ok = all(passed for passed, _ in results)
    said = ", ".join(text for _, text in results if text)
    if said:
        print(f"OK: {said}" if ok else f"FAIL: {said}; see the lines above")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
