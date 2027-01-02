r"""Fail on caption-rule breaks, repo-internal paths, out-of-order float references and tints a table would cut
in the .tex a paper compiles; warn on source hygiene.

usage: check_tex.py <root.tex> [--aux main.aux] [--leak REGEX]     exit 1 and list each hit, 0 if clean

Reads the root file and every file it reaches through \input / \include, so a
template's instruction document or a stale section that nothing inputs is not
read. Four checks, one owner each:

- Captions (rule in paper-table-craft / paper-figure-craft): no pointer at
  another float or the prose (\ref{}, \S, Appendix, Table~, Figure~, "the
  text"), at most 700 characters, and no number in the bold takeaway (the
  caption's first \textbf{...}); the digits of a name (Model-2B, 3DBench, a
  version such as 4.5) and math are not numbers. The legend after it is not checked
  for numbers. Generated and hand-written captions are checked alike.
  Commented-out text is ignored.
- Repo-internal paths: the .tex ships to Overleaf, co-authors and the
  submission source with its comments, so no line of it, comments included, may
  name result pages, run outputs, a script by its path or machines. --leak adds
  the project's own words (host names, hardware) to the built-in pattern.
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

WARN lines do not fail the run: a caption over 600 characters (paper-table-craft's length, the 700 above is only
the hard stop); a .py file named without a directory; a table with bold numbers whose first column is p{...}, where a long row label wraps without an
Overfull \hbox (paper-table-craft); a header cell with a direction arrow and no
"(unit)" in it or in the header spanning it (paper-table-craft; right when the
quantity has no unit); a table column or row, or a number in the prose, printed on
a 0-1 scale (0.645; paper-table-craft prints a proportion as 64.5; the message
names what stays on 0-1); a sentence, in a caption or the prose, that says which
rows a table hides or that others score far higher (paper-table-craft); each such number or sentence has a
line of its own, so a comparison with an older version names only the new one; and the greppable part of manuscript-craft.md section 5
(a plain space before \cite or \ref, a raster image, 2x for 2$\times$, a lowercase
\mathcal), plus [VERIFY] markers left in the text. A co-author's note macro is
never reported: those stay.
"""
import argparse
import os
import re
import sys

CAPTION_AIM_CHARS = 600
CAPTION_MAX_CHARS = 700
CAPTION_BANNED = (
    (r"\\ref\{", r"\ref{} to another label"),
    (r"\\S(?![a-zA-Z])", r"\S section pointer"),
    (r"\bApp(?:endix)?\b", "appendix pointer"),
    (r"(?:Table|Figure)~", "pointer at another float"),
    (r"\bthe text\b", "deferral to the prose"),
)
LEAK = r"(docs/|outputs/|eval_res|/shared/|/home/|[\w.-]/[\w.-]+\.py\b)"
SCRIPT = re.compile(r"[\w-]+\.py\b")
INPUT = r"\\(?:input|include)\{([^}]+)\}"
REF = r"\\(?:ref|[cC]ref|[aA]utoref|labelcref|[cC]refrange)\*?\{([^}]+)\}"
FLOATS = ("figure", "table", "algorithm")
ARROW = re.compile(r"\\(?:up|down)arrow|[↑↓]")
KEPT_ON_0_1 = "right as it is for a count per episode, a correlation, a distance, a setting or an AUC kept on 0-1"
ON_0_1 = r"(?:0\.\d{2,}|1\.0{2,})"  # 0.645, 0.51, 1.00; one decimal (0.3) may already be a percentage
# such a number in the prose: not a version (0.19.0), a length (0.48\textwidth, 0.5ex), a time, a size or a percentage
PROSE_0_1 = re.compile(r"(?<![\w.,\\-])0\.\d{2,}(?!\.?\d|(?:pt|cm|mm|in|em|ex)\b|\\[a-z]*(?:width|height)"
                       r"|(?:~|\\,|\s)?(?:\\?%|(?:s|ms|GB|seconds?|hours?)\b))")
NOT_PROSE = (r"\\begin\{(tabular\*?|tikzpicture|verbatim|lstlisting|equation\*?|align\*?)\}.*?\\end\{\1\}"
             r"|\\def\\tabrows\{.*?\\bottomrule|(?<!\\)\$[^$]*?(?<!\\)\$|\\\$\s*[\d.,]+")  # math and prices too
# "we omit systems that score higher", "systems that score far above ours"
HIDDEN_ROWS = re.compile(r"\b(?:omits?|omitted|omitting|leaves? out|left out|do(?:es)? not list)\b[^.]{0,160}?\b(?:scores?|larger|higher)\b"
                         r"|\bscores?\s+(?:far|much|well)\s+(?:above|higher)\b", re.I)
HYGIENE = (  # manuscript-craft.md section 5, what a pattern can see
    (r"[A-Za-z0-9] +\\(?:cite[tp]?|ref|eqref)\{", r"plain space before \cite or \ref; write ~"),
    (r"(?i)\\includegraphics(?:\[[^]]*\])?\{[^}]*\.(?:png|jpe?g)\}", "raster image; right for a photo or a render, otherwise include a PDF"),
    (r"\d ?x(?: |-)(?:faster|speedup|smaller|larger|less|more)", r"multiplier written x; write $\times$"),
    (r"\\mathcal\{[a-z]", r"\mathcal takes uppercase only"),
    (r"\[VERIFY\]", "[VERIFY] marker; find the correct information or ask the user"),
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
                later = (f"first referenced at {first[other]}; move the float's source or reorder the sentences, do not "
                         "cite it earlier only for the order" if other in first else
                         "never referenced; cite it where the text makes its point")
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


def wrapping_labels(table):
    r"""True when a tabular with bold numbers in its body sets its first column as p{...}, m{...} or b{...}."""
    if not re.search(r"\\midrule.*\\textbf\{[\d$-]", table, re.S):
        return False
    for m in re.finditer(r"\\begin\{tabular([*x]?)\}(?:\[[^]]*\])?\{", table):
        columns = braced(table, m.end() - 1)
        if m[1]:  # tabular* and tabularx take a width first
            columns = braced(table, m.end() + len(columns) + 1)
        while lead := re.match(r"[\s|]+|[@!>](?=\{)", columns):
            columns = columns[lead.end():]
            if lead[0] in "@!>":
                columns = columns[len(braced(columns, 0)) + 2:]
        if re.match(r"[pmb]\{", columns):
            return True
    return False


def tint_macros(tex):
    r"""\rowcolor and every macro whose definition contains it."""
    names = {"rowcolor"}
    for m in re.finditer(r"\\(?:(?:new|renew|provide)command\*?\s*\{?|def\s*)\\([A-Za-z]+)\}?[^{\n]*\{", tex):
        if "\\rowcolor" in braced(tex, m.end() - 1):
            names.add(m[1])
    return names


def table_rows(rows):
    r"""[(first column, end column, cell)] for each row of a tabular's source, \multicolumn spans counted."""
    out = []
    for row in split_top(re.sub(r"\\cmidrule(?:\([^)]*\))?\{[^}]*\}|\\midrule|\\addlinespace(?:\[[^]]*\])?", " ", rows), r"\\"):
        cells, col = [], 0
        for cell in split_top(row, "&"):
            span = re.match(r"\s*\\multicolumn\{(\d+)\}", cell)
            width = int(span[1]) if span else 1
            cells.append((col, col + width, cell.strip()))
            col += width
        out.append(cells)
    return out


def header(table):
    r"""The header rows, and the columns with a "(unit)" or \times 10^k somewhere in them."""
    m = re.search(r"\\toprule(.*?)\\midrule", table, re.S)
    rows = table_rows(m[1]) if m else []
    return rows, {c for cells in rows for a, b, cell in cells if re.search(r"\([^()]+\)|\\times", cell) for c in range(a, b)}


def unitless_arrows(table):
    """Header cells with a direction arrow and no unit, their own or in the header rows around them."""
    rows, united = header(table)
    return [cell for cells in rows for a, b, cell in cells if ARROW.search(cell) and not united & set(range(a, b))]


def printed(cell):
    """The number a body cell prints, without its marks and tint; None for text, -- or two numbers."""
    bare = re.sub(r"\\cellcolor(?:\[[^]]*\])?\{[^}]*\}|\\[a-zA-Z]+|[{}$\s]", "", cell)
    return bare if re.fullmatch(r"-?\d[\d,]*(?:\.\d+)?", bare) else None


def on_0_1(values):
    return bool(values) and all(0 <= float(v.replace(",", "")) <= 1 for v in values) and any(
        re.fullmatch(ON_0_1, v) for v in values)


def fractions_in(table):
    """Columns, then rows of two or more numbers, whose every number lies on a 0-1 scale and has no unit."""
    m = re.search(r"\\toprule.*?\\midrule(.*?)\\bottomrule", table, re.S)
    if not m:
        return []
    heads, seen = header(table)
    body = [[(a, printed(cell), cell) for a, b, cell in cells if b == a + 1] for cells in table_rows(m[1])]
    out = []
    for col in sorted({a for cells in body for a, v, _ in cells if v} - seen):
        if on_0_1([v for cells in body for a, v, _ in cells if a == col and v]):
            seen.add(col)
            out.append(" / ".join(cell for cells in heads for a, b, cell in cells if a <= col < b and cell))
    for cells in body:  # benchmarks as rows: the unit then stands in the row label
        values = [v for a, v, _ in cells if v and a not in seen]
        if len(values) > 1 and on_0_1(values) and not re.search(r"\(\\[%$][^()]*\)|\\times", cells[0][2]):
            out.append(cells[0][2])
    return out


def prose_fractions(src):
    """(line number, number) for each 0-1 number in the running text."""
    text = src if r"\begin{document}" not in src else re.sub(  # the preamble is not prose
        r"\A.*?\\begin\{document\}", lambda m: "\n" * m[0].count("\n"), src, flags=re.S)
    text = re.sub(NOT_PROSE, lambda m: " " + "\n" * m[0].count("\n"), text, flags=re.S)
    return [(i, n) for i, line in enumerate(text.splitlines(), 1) for n in PROSE_0_1.findall(line)]


def hidden_rows(text):
    """(line number, its words) for each sentence that tells the reader a row was left out or scores higher than ours."""
    return [(text.count("\n", 0, m.start()) + 1, " ".join(m[0].split())) for m in HIDDEN_ROWS.finditer(text)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root")
    ap.add_argument("--aux", help="the compile's .aux (default: beside the root file)")
    ap.add_argument("--leak", metavar="REGEX", help="the project's own words, on top of the built-in pattern")
    a = ap.parse_args()
    base, hits, warnings, n = os.path.dirname(os.path.abspath(a.root)), [], [], 0
    fractions, scripts, hidden = [], [], []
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
                hits.append(f"{rel}: caption is {len(cap)} chars, over {CAPTION_MAX_CHARS}; rewrite it whole to about "
                            f"{CAPTION_AIM_CHARS}, trimming it to just under {CAPTION_MAX_CHARS} is not the fix: {cap[:60]}…")
            elif len(cap) > CAPTION_AIM_CHARS:
                warnings.append(f"{rel}: caption is {len(cap)} chars, rewrite it whole to about {CAPTION_AIM_CHARS}: {cap[:60]}…")
        for i, line in enumerate(src.splitlines(), 1):
            if leak.search(line):
                hits.append(f"{rel}:{i}: repo-internal path: {line.strip()[:100]}")
            elif name := SCRIPT.search(line):
                scripts.append(f"{rel}:{i} ({name[0]})")
        for table in tables(uncomment(src)):
            label = re.search(r"\\label\{([^}]*)\}", table)
            where = f"{rel}: {label[1] if label else 'a table without a label'}"
            if re.search(r"\\extracolsep\s*\{?\\(?:fill|stretch)", table) and re.search(rf"\\(?:{tint})\b", table):
                hits.append(f"{where}: \\extracolsep{{\\fill}} cuts its \\rowcolor rows into pieces; widen \\tabcolsep")
            if wrapping_labels(table):
                warnings.append(f"{where}: the label column is p{{...}}, so a long row label wraps and nothing reports it; "
                                "use l, then shorten the headers or the label, or widen the table")
            if bare := unitless_arrows(table):
                warnings.append(f"{where}: header arrow with no (unit), right only if the quantity has none: "
                                + "; ".join(bare))
            if scores := fractions_in(table):
                warnings.append(f"{where}: numbers on a 0-1 scale, a proportion prints times 100 (0.645 -> 64.5), {KEPT_ON_0_1}: "
                                + "; ".join(scores))
        fractions += [f"{rel}:{i}: {number} on a 0-1 scale in the prose; a proportion is written as a percentage"
                      for i, number in prose_fractions(uncomment(src))]
        hidden += [f"{rel}:{i}: '{words}' says which rows a table hides or that others score higher; call the printed rows "
                   "selected, and say that the marks rank the rows shown" for i, words in hidden_rows(uncomment(src))]
    if fractions:
        warnings += fractions + [f"a 0-1 number in the prose is {KEPT_ON_0_1}"]
    warnings += hidden
    if scripts:
        warnings.append("a .py file is named, right when the paper is about that file (a program the method writes), not for "
                        "a script of the repo: " + ", ".join(scripts))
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
