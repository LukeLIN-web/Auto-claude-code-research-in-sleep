r"""Fail on caption-rule breaks, repo-internal paths, out-of-order float references and tints a table would cut
in the .tex a paper compiles; warn on source hygiene.

usage: check_tex.py <root.tex> [--aux main.aux] [--leak REGEX]     exit 1 and list each hit, 0 if clean

Reads the root file and every file it reaches through \input / \include, so a
template's instruction document or a stale section that nothing inputs is not
read. Four checks, one owner each:

- Captions (rule in paper-table-craft / paper-figure-craft): no pointer at
  another float or the prose (\ref{}, \S, Appendix, Table~, Figure~, "the
  text"), at most 1200 characters, and no number in the bold takeaway (the
  caption's first \textbf{...}); the digits of a name (Model-2B, 3DBench, a
  version such as 4.5) and math are not numbers. The legend after it is not checked
  for numbers. Generated and hand-written captions are checked alike.
  Commented-out text is ignored.
- Repo-internal paths: the .tex ships to Overleaf, co-authors and the
  submission source with its comments, so no line of it, comments included, may
  name result pages, run outputs, scripts or machines. --leak adds the
  project's own words (host names, hardware) to the built-in pattern.
- Float reference order (manuscript-craft final-pass checklist): within each
  numbering series (figures, tables, algorithms; an appendix's "A.1, A.2" is its
  own series), the floats' first references in reading order come in numbering
  order, so Figure 4 is never cited before Figure 3; a float never referenced
  counts as referenced last. Numbers and kinds come from the compile's .aux
  (cleveref's type, else hyperref's anchor), so compile first; --aux defaults to
  the .aux beside the root file.
- Tinted rows (rule in paper-table-craft): a table with \extracolsep{\fill} and
  \rowcolor, or a macro that expands to it, prints each tinted row in pieces,
  since colortbl leaves the stretch glue untinted.

WARN lines do not fail the run: a header cell with a direction arrow and no
"(unit)" in it or in the header spanning it (paper-table-craft; right when the
quantity has no unit), and the greppable part of manuscript-craft.md section 5
(a plain space before \cite or \ref, a raster image, 2x for 2$\times$, a lowercase
\mathcal), plus [VERIFY] markers left in the text. A co-author's note macro is
never reported: those stay.
"""
import argparse
import os
import re
import sys

CAPTION_MAX_CHARS = 1200
CAPTION_BANNED = (
    (r"\\ref\{", r"\ref{} to another label"),
    (r"\\S(?![a-zA-Z])", r"\S section pointer"),
    (r"\bApp(?:endix)?\b", "appendix pointer"),
    (r"(?:Table|Figure)~", "pointer at another float"),
    (r"\bthe text\b", "deferral to the prose"),
)
LEAK = r"(docs/|outputs/|eval_res|/shared/|/home/|[A-Za-z_]+\.py\b)"
INPUT = r"\\(?:input|include)\{([^}]+)\}"
REF = r"\\(?:ref|[cC]ref|[aA]utoref|labelcref|[cC]refrange)\*?\{([^}]+)\}"
FLOATS = ("figure", "table", "algorithm")
ARROW = re.compile(r"\\(?:up|down)arrow|[↑↓]")
HYGIENE = (  # manuscript-craft.md section 5, what a pattern can see
    (r"[A-Za-z0-9] +\\(?:cite[tp]?|ref|eqref)\{", r"plain space before \cite or \ref; write ~"),
    (r"(?i)\\includegraphics(?:\[[^]]*\])?\{[^}]*\.(?:png|jpe?g)\}", "raster image; include a PDF"),
    (r"\d ?x(?: |-)(?:faster|speedup|smaller|larger|less|more)", r"multiplier written x; write $\times$"),
    (r"\\mathcal\{[a-z]", r"\mathcal takes uppercase only"),
    (r"\[VERIFY\]", "[VERIFY] marker"),
)


def uncomment(tex):
    return re.sub(r"(?<!\\)%.*", "", tex)


def walk(root):
    """(path, line number, uncommented text) in reading order, each \\input / \\include expanded where it stands."""
    base, seen = os.path.dirname(os.path.abspath(root)), set()

    def visit(path):
        if path in seen or not os.path.isfile(path):
            return
        seen.add(path)
        for i, line in enumerate(open(path, encoding="utf-8").read().splitlines(), 1):
            for k, part in enumerate(re.split(INPUT, uncomment(line))):  # text, name, text, ...
                if k % 2:
                    p = os.path.join(base, part)
                    yield from visit(p if p.endswith(".tex") else p + ".tex")
                else:
                    yield path, i, part

    yield from visit(os.path.abspath(root))


def tex_files(root):
    """The root file and everything it reaches through \\input / \\include, in reading order."""
    return list(dict.fromkeys(path for path, _, _ in walk(root)))


def braced(tex, start):
    """The text of the group whose opening brace is at tex[start], braces matched."""
    depth = 0
    for k in range(start, len(tex)):
        depth += {"{": 1, "}": -1}.get(tex[k], 0)
        if depth == 0:
            return tex[start + 1:k]
    return tex[start + 1:]


def captions(tex):
    r"""The text inside every \caption{...} / \captionof{...}{...}."""
    for m in re.finditer(r"\\caption(?:of\{[a-z]+\})?(?:\[[^]]*\])?\{", tex):
        yield braced(tex, m.end() - 1)


def takeaway_numbers(cap):
    r"""The numbers in the caption's bold takeaway: not its math, macros, or names that carry digits."""
    m = re.search(r"\\textbf\{", cap)
    if not m:
        return []
    t = re.sub(r"\$[^$]*\$|\\[a-zA-Z]+", " ", braced(cap, m.end() - 1))
    t = re.sub(r"[A-Za-z][\w.]*-[\w.-]*|[A-Za-z]+\d[\w.]*", " ", t)  # Model-2B, GPT-5.5; Model3, cite keys
    t = re.sub(r"(?<![\w.])\d+(?![KMB]\b)[A-Z][\w-]*", " ", t)  # 3DBench, 2D; not 10K
    nums = re.findall(r"(?<![\w.])\d+(?:[,.]\d+)*(?:\{,\}\d+)*k?", t)
    return [n for n in nums if not re.fullmatch(r"\d(?:\.\d+)+", n)]  # a version: Model 4.5, v1.0.1


def float_numbers(aux):
    """label -> (kind, series, n, printed) for every figure, table and algorithm the compile numbered."""
    text = open(aux, encoding="utf-8", errors="replace").read()
    kinds = dict(re.findall(r"^\\newlabel\{([^}]*)@cref\}\{\{\[(\w+)\]", text, re.M))
    out = {}
    for line in text.splitlines():
        m = re.match(r"\\newlabel\{([^}@]*)\}\{\{([^{}]*)\}", line)
        anchor = re.search(r"\{(\w+)\.[^{}]*\}\{[^{}]*\}\}\s*$", line)
        kind = m and (kinds.get(m[1]) or anchor and anchor[1])
        num = m and re.fullmatch(r"(.*?)(\d+)", m[2])
        if kind in FLOATS and num:
            out[m[1]] = (kind, num[1], int(num[2]), m[2])
    return out


def order_hits(root, aux):
    """Hits where a float's first reference comes before that of a lower-numbered float in its series."""
    base, floats, first = os.path.dirname(os.path.abspath(root)), float_numbers(aux), {}
    for path, i, text in walk(root):
        for group in re.findall(REF, text):
            for label in (s.strip() for s in group.split(",")):
                if label in floats and label not in first:
                    first[label] = f"{os.path.relpath(path, base)}:{i}"
    name = lambda label: f"{floats[label][0].capitalize()} {floats[label][3]} ({label})"
    rank = {label: k for k, label in enumerate(first)}  # reading order of first references; never cited ranks last
    hits, skipped = [], set()
    for label in first:
        kind, series, n, _ = floats[label]
        for other in sorted(floats, key=lambda o: floats[o][2]):
            k, s, m, _ = floats[other]
            if (k, s) == (kind, series) and m < n and rank.get(other, len(rank)) > rank[label] and other not in skipped:
                skipped.add(other)  # one hit per float jumped over, at the first reference that jumps it
                later = f"first referenced at {first[other]}" if other in first else "never referenced"
                hits.append(f"{first[label]}: {name(label)} is first referenced before {name(other)}, {later}")
    return hits, len(floats)


def split_top(tex, sep):
    """tex split at each `sep` that stands outside every brace group."""
    parts, depth, start, k = [], 0, 0, 0
    while k < len(tex):
        if depth == 0 and tex.startswith(sep, k):
            parts.append(tex[start:k])
            k = start = k + len(sep)
            continue
        if tex[k] == "\\":
            k += 2  # an escaped character: \\&, \\{, or a row end inside \\shortstack
            continue
        depth += {"{": 1, "}": -1}.get(tex[k], 0)
        k += 1
    return parts + [tex[start:]]


def tables(tex):
    """The body of every table environment."""
    return [m[2] for m in re.finditer(r"\\begin\{((?:wrap)?table\*?)\}(.*?)\\end\{\1\}", tex, re.S)]


def tint_macros(tex):
    r"""\rowcolor and every macro whose definition contains it."""
    names = {"rowcolor"}
    for m in re.finditer(r"\\(?:(?:new|renew|provide)command\*?\s*\{?|def\s*)\\([A-Za-z]+)\}?[^{\n]*\{", tex):
        if "\\rowcolor" in braced(tex, m.end() - 1):
            names.add(m[1])
    return names


def unitless_arrows(table):
    r"""Header cells with a direction arrow and no "(unit)" or \times 10^k, their own or in the header rows around them."""
    m = re.search(r"\\toprule(.*?)\\midrule", table, re.S)
    if not m:
        return []
    header, rows = re.sub(r"\\cmidrule(?:\([^)]*\))?\{[^}]*\}", " ", m[1]), []
    for row in split_top(header, r"\\"):
        cells, col = [], 0
        for cell in split_top(row, "&"):
            span = re.match(r"\s*\\multicolumn\{(\d+)\}", cell)
            width = int(span[1]) if span else 1
            cells.append((col, col + width, cell.strip()))
            col += width
        rows.append(cells)
    united = {c for cells in rows for a, b, cell in cells if re.search(r"\([^()]+\)|\\times", cell) for c in range(a, b)}
    return [cell for cells in rows for a, b, cell in cells if ARROW.search(cell) and not united & set(range(a, b))]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root")
    ap.add_argument("--aux", help="the compile's .aux (default: beside the root file)")
    ap.add_argument("--leak", metavar="REGEX", help="the project's own words, on top of the built-in pattern")
    a = ap.parse_args()
    base, hits, warnings, n = os.path.dirname(os.path.abspath(a.root)), [], [], 0
    leak = re.compile(f"{LEAK}|{a.leak}" if a.leak else LEAK)
    files = tex_files(a.root)
    tint = "|".join(sorted(tint_macros("\n".join(uncomment(open(f, encoding="utf-8").read()) for f in files))))
    for path in files:
        rel, src = os.path.relpath(path, base), open(path, encoding="utf-8").read()
        for cap in captions(uncomment(src)):
            n += 1
            for pattern, what in CAPTION_BANNED:
                if re.search(pattern, cap):
                    hits.append(f"{rel}: caption carries a {what}: {cap[:60]}…")
            if takeaway_numbers(cap):
                hits.append(f"{rel}: caption's bold takeaway carries a number {takeaway_numbers(cap)}: {cap[:60]}…")
            if len(cap) > CAPTION_MAX_CHARS:
                hits.append(f"{rel}: caption is {len(cap)} chars, over {CAPTION_MAX_CHARS}; rewrite it whole")
        for i, line in enumerate(src.splitlines(), 1):
            if leak.search(line):
                hits.append(f"{rel}:{i}: repo-internal path: {line.strip()[:100]}")
        for table in tables(uncomment(src)):
            label = re.search(r"\\label\{([^}]*)\}", table)
            where = f"{rel}: {label[1] if label else 'a table without a label'}"
            if re.search(r"\\extracolsep\s*\{?\\(?:fill|stretch)", table) and re.search(rf"\\(?:{tint})\b", table):
                hits.append(f"{where}: \\extracolsep{{\\fill}} cuts its \\rowcolor rows into pieces; widen \\tabcolsep")
            if bare := unitless_arrows(table):
                warnings.append(f"{where}: header arrow with no (unit), right only if the quantity has none: "
                                + "; ".join(bare))
    for pattern, what in HYGIENE:
        found = [f"{os.path.relpath(path, base)}:{i}" for path, i, text in walk(a.root) if re.search(pattern, text)]
        if found:
            warnings.append(f"{what}: {', '.join(found[:8])}{f' and {len(found) - 8} more' if len(found) > 8 else ''}")
    aux = a.aux or os.path.splitext(a.root)[0] + ".aux"
    if os.path.isfile(aux):
        order, n_floats = order_hits(a.root, aux)
        hits += order
    else:
        hits.append(f"no .aux at {aux}: compile first, or pass --aux <outdir>/main.aux")
        n_floats = 0
    for h in hits:
        print(h)
    for w in warnings:
        print("WARN", w)
    print(f"{n} captions, {n_floats} numbered floats and {len(files)} files read; "
          f"{len(hits)} hits, {len(warnings)} warnings")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
