# /// script
# requires-python = ">=3.9"
# dependencies = ["pymupdf"]
# ///
r"""Measure every float of a compiled paper and say which neighbours fit side by side.

usage: uv run float_sizes.py <build dir | main.pdf> [--pages 14-20] [--sep 3]

One line per float in page order: its number and label, page, natural and printed width in pt and as shares of
\textwidth, and the height of its body and of its caption. Then one line per pair of neighbours on one-column pages,
with their heights stacked and side by side, and the full-width floats of two-column pages that fit in one column.

Natural width is what the content needs, not what it was stretched to:
- a table: the widest cell of each column, plus 2 x --sep pt between columns (a plain tabular at that \tabcolsep).
  A cell that was wrapped counts as wide as it was wrapped. "trimmed" is the same table with the citations dropped
  from its row names and each column header stacked one word a line.
- a figure: its left labels plus the widest line of text beside them, type at its printed size. That is a floor
  (marked >=): marks need room too, and a diagram or a picture may need all of its printed width.

Read from the PDF, so nothing is compiled again; labels come from the .aux beside it. Two floats already side by side
are marked and are no pair. Neighbours are neighbours on the page: look in the source before moving one past another.
"""
import argparse
import collections
import re
import sys
from pathlib import Path

import pymupdf

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "paper-table-craft/scripts"))
import check_table_font as font  # noqa: E402

ROW_SHARE = 0.97   # of \textwidth: what two floats in one row may take together
CELL_GAP = 5.0     # pt; words closer than this on one line are one cell
FLOATSEP = 12.0    # pt between two stacked floats
CITATION = re.compile(r"\s*(?:[(\[][^()\[\]]*(?:19|20)\d\d[a-z]?[)\]]|[(\[][?,; ]+[)\]]|\[[\d,; –-]+\])$")


def cells_in(page, box):
    """[(y, [cell, ...]), ...] from the top: a cell is the words of one line that stand together, each (x0, x1, text)."""
    lines = []
    for x0, y0, x1, y1, text, *_ in sorted(page.get_text("words"), key=lambda w: w[1] + w[3]):
        y = (y0 + y1) / 2
        if not (box.x0 - 3 <= (x0 + x1) / 2 <= box.x1 + 3 and box.y0 - 1 <= y <= box.y1 + 1):
            continue
        if not lines or y - lines[-1][0] >= 0.35 * (y1 - y0):
            lines.append((y, []))
        lines[-1][1].append((x0, x1, text))
    rows = []
    for y, words in lines:
        cells = []
        for word in sorted(words):
            if cells and word[0] - max(w[1] for w in cells[-1]) < CELL_GAP:
                cells[-1].append(word)
            else:
                cells.append([word])
        rows.append((y, cells))
    return rows


def ends(cell):
    return cell[0][0], max(w[1] for w in cell)


def width(cell):
    return ends(cell)[1] - ends(cell)[0]


def without_citation(cell):
    """A row name's width up to its citation."""
    kept = CITATION.sub("", " ".join(w[2] for w in cell)).split()
    return width(cell[:len(kept)]) if kept else width(cell)


def table_width(rows, sep, head=None):
    """The width a plain tabular of these cells needs. A cell over several columns only has to fit across them, and a
    line of one cell (a block title) only across the table. With head, the y the header ends at, the trimmed width."""
    full = max((cells for _, cells in rows), key=len)
    columns = [[*ends(c), 0.0] for c in full]
    for _, cells in rows:
        if len(cells) == len(full):
            for column, cell in zip(columns, cells):
                column[0], column[1] = min(column[0], ends(cell)[0]), max(column[1], ends(cell)[1])
    spans = []
    for y, cells in rows:
        for cell in cells:
            over = [c for c in columns if min(ends(cell)[1], c[1]) > max(ends(cell)[0], c[0])]
            if len(cells) == 1 and len(full) > 1:
                spans.append((columns, width(cell)))
            elif len(over) == 1:
                need = width(cell)
                if head and y < head:
                    need = max(w[1] - w[0] for w in cell)
                elif head and over[0] is columns[0]:
                    need = without_citation(cell)
                over[0][2] = max(over[0][2], need)
            elif over:
                spans.append((over, width(cell)))
    for over, need in sorted(spans, key=lambda s: len(s[0])):
        lack = need - sum(c[2] for c in over) - 2 * sep * (len(over) - 1)
        for column in over:
            column[2] += max(lack, 0) / len(over)
    return sum(c[2] for c in columns) + 2 * sep * (len(columns) - 1)


def table_sizes(page, bounds, sep):
    """(natural, trimmed) width of a table; tabulars side by side under one caption add up."""
    natural = trimmed = -FLOATSEP
    for box in bounds:
        rows = cells_in(page, box)
        rules = sorted(y for x0, x1, y in font.horizontal_rules(page)
                       if abs(x0 - box.x0) <= font.END_TOL and abs(x1 - box.x1) <= font.END_TOL and box.y0 < y < box.y1 - 1)
        natural += FLOATSEP + (table_width(rows, sep) if rows else 0)
        trimmed += FLOATSEP + (table_width(rows, sep, rules[0] if rules else box.y0) if rows else 0)
    return natural, min(natural, trimmed)


def figure_width(rows, sep):
    """Its left labels plus the widest line of text beside them."""
    edge = None
    for x0, x1 in sorted(ends(c) for _, cells in rows for c in cells):
        if edge is not None and x0 > edge:
            break
        edge = max(edge or x1, x1)

    def widest(left):
        lines = [[width(c) for c in cells if (ends(c)[1] <= edge) == left] for _, cells in rows]
        return max((sum(w) + 2 * sep * (len(w) - 1) for w in lines if w), default=0)

    return widest(True) + (2 * sep + widest(False) if widest(False) else 0)


def drawn_in(page, box):
    """The rectangle a figure's marks, pictures and words fill inside the space it was given."""
    rects = [pymupdf.Rect(d["rect"]) for d in page.get_drawings()] + [
        pymupdf.Rect(i["bbox"]) for i in page.get_image_info()] + [pymupdf.Rect(w[:4]) for w in page.get_text("words")]
    inside = [r for r in rects if box.contains((r.tl + r.br) / 2)]
    if not inside:
        return None
    return pymupdf.Rect(max(box.x0, min(r.x0 for r in inside)), max(box.y0, min(r.y0 for r in inside)),
                        min(box.x1, max(r.x1 for r in inside)), min(box.y1, max(r.y1 for r in inside)))


def shared(a, b):
    """The width two rectangles have in common."""
    return min(a.x1, b.x1) - max(a.x0, b.x0)


def floats(doc, pages, sep):
    """(the floats of these pages in page order, \\textwidth, \\columnwidth), all in pt."""
    prose = font.prose_blocks(doc)
    paragraphs = [r for rects in prose.values() for r in rects]
    if not paragraphs:
        sys.exit("no paragraph found, so no text width to measure against")
    area = pymupdf.Rect(paragraphs[0])
    for r in paragraphs:
        area |= r
    columns = collections.Counter(round(r.width) for r in paragraphs if r.width < 0.6 * area.width)
    middle = (area.x0 + area.x1) / 2
    found, two_columns = [], bool(columns)
    for pno, page in enumerate(doc, 1):
        if prose[pno]:  # a page of floats alone is set like the page before it
            two_columns = sum(r.width < 0.6 * area.width for r in prose[pno]) > len(prose[pno]) / 2
        if pno not in pages:
            continue
        blocks = page.get_text("dict")["blocks"]
        caps = font.captions(blocks)
        groups = font.rule_groups(font.horizontal_rules(page), caps)
        tables = {n: font.table_bounds(cap, groups, blocks, middle) for kind, n, cap in caps if kind == "Table"}
        for kind, number, cap in caps:
            if kind == "Table":
                bounds = [g for g in tables[number]  # not the tabular under the caption beside this one
                          if not any(k == "Table" and g in tables[n] and shared(g, c) > shared(g, cap) for k, n, c in caps)]
                natural, trimmed = table_sizes(page, bounds, sep) if bounds else (0, 0)
            else:
                space = font.figure_bounds(cap, caps, [g for t in tables.values() for g in t], prose[pno], area, middle)
                body = drawn_in(page, space)
                bounds = [body] if body else []
                rows = cells_in(page, body) if body else []
                natural = trimmed = figure_width(rows, sep) if rows else body.width if body else 0
            if natural <= 0:
                print(f"{kind} {number} p.{pno}: not measured, no body found next to its caption")
                continue
            body = pymupdf.Rect(bounds[0])
            for b in bounds:
                body |= b
            found.append({"name": f"{kind} {number}", "page": pno, "natural": natural, "trimmed": trimmed,
                          "printed": body.width, "height": body.height, "caption": cap.height, "cap_width": cap.width,
                          "two_columns": two_columns, "full_width": cap.x0 < middle < cap.x1, "box": cap | body})
    return found, area.width, columns.most_common(1)[0][0] if columns else area.width


def beside(one, two):
    """Whether two floats already stand side by side."""
    a, b = one["box"], two["box"]
    return one["page"] == two["page"] and min(a.y1, b.y1) > max(a.y0, b.y0) and (a.x1 <= b.x0 or b.x1 <= a.x0)


def pair_line(one, two, text):
    """What setting two neighbours in one row takes, and what it saves."""
    share = {key: (one[key] / text, two[key] / text) for key in ("natural", "trimmed")}
    total = {key: sum(share[key]) for key in share}
    key = "natural" if total["natural"] <= ROW_SHARE else "trimmed"
    verdict = {"natural": "FITS", "trimmed": "FITS TRIMMED ({:.2f} + {:.2f})".format(*share["trimmed"])}[key]
    line = "  {} + {}: {:.2f} + {:.2f} = {:.2f}; ".format(one["name"], two["name"], *share["natural"], total["natural"])
    if total[key] > ROW_SHARE:
        return line + f"too wide by {(total['trimmed'] - ROW_SHARE) * text:.0f} pt even trimmed"
    spare = (ROW_SHARE - total[key]) * text / 2
    row = max(f["height"] + f["caption"] * max(1, f["cap_width"] / (f[key] + spare)) for f in (one, two))
    stacked = sum(f["height"] + f["caption"] for f in (one, two)) + FLOATSEP
    return line + f"{verdict}; stacked {stacked:.0f} pt, side by side about {row:.0f} pt"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("build", type=Path)
    ap.add_argument("--pages", help="PDF pages to read, e.g. 5,14-17 (default: all)")
    ap.add_argument("--sep", type=float, default=3, help=r"\tabcolsep of the natural width, pt")
    a = ap.parse_args()
    pdf = a.build / "main.pdf" if a.build.is_dir() else a.build
    doc = pymupdf.open(pdf)
    pages = font.parse_pages(a.pages, len(doc)) if a.pages else range(1, len(doc) + 1)
    found, text, column = floats(doc, pages, a.sep)
    aux, labels = pdf.with_suffix(".aux"), {}
    for label, number in (font.label_numbers(aux) if aux.is_file() else {}).items():
        kind = {"tab": "Table", "fig": "Figure"}.get(label[:3])
        if kind and "@" not in label:
            labels[f"{kind} {number}"] = label
    print(f"\\textwidth {text:.0f} pt" + (f", \\columnwidth {column:.0f} pt" if column < text else ""))
    for f in found:
        table = f["name"].startswith("Table")
        trimmed = f", trimmed {f['trimmed']:.0f}" if f["trimmed"] < f["natural"] - 1 else ""
        print(f"{f['name']:<12}p.{f['page']:<3} {labels.get(f['name'], ''):<26} natural {'' if table else '>='}"
              f"{f['natural']:.0f} pt ({f['natural'] / text:.2f}){trimmed}; printed {f['printed']:.0f} "
              f"({f['printed'] / text:.2f}); height {f['height']:.0f} + caption {f['caption']:.0f}"
              + "".join(f"; beside {g['name']}" for g in found if not f["two_columns"] and beside(f, g)))
    pairs = [(one, two) for one, two in zip(found, found[1:])
             if not (one["two_columns"] or two["two_columns"] or beside(one, two))]
    if pairs:
        print(f"neighbours on one-column pages; a row holds two whose widths add up to at most {ROW_SHARE}\\textwidth:")
        print("\n".join(pair_line(one, two, text) for one, two in pairs))
    narrow = [f"{f['name']} ({'' if f['name'].startswith('Table') else '>='}{f['natural']:.0f} pt)" for f in found
              if f["two_columns"] and f["full_width"] and f["natural"] <= column]
    if narrow:
        print("full width on a two-column page, though it fits \\columnwidth: " + ", ".join(narrow))


if __name__ == "__main__":
    main()
