#!/usr/bin/env python3
"""Convert a paper's own table or figure caption from its .tex source to HTML, mechanically.

    tex_to_html.py table   tables/main.tex   --macro 'method=Ours'  > table.html
    tex_to_html.py caption figures/teaser.tex --macro 'method=Ours'  > caption.html

`table` prints the booktabs tabular as <table class="ptab"> (header rows with their
\\multicolumn spans, one <tbody> per \\multicolumn{N}{l}{...} group row, \\rowcolor rows
as class="ours"), then the caption. `caption` prints only the caption. Bold, underline,
emphasis, daggers and simple math survive; \\cite and \\label are dropped. Anything the
converter does not know stops it with the leftover text, so no cell is silently altered.
"""

import argparse
import html
import re
import sys

GREEK = dict(zip("alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron pi rho sigma tau upsilon phi chi psi omega".split(),
                 "αβγδεζηθικλμνξοπρστυφχψω"))
GREEK.update({"Delta": "Δ", "Gamma": "Γ", "Lambda": "Λ", "Sigma": "Σ", "Phi": "Φ", "Omega": "Ω", "Pi": "Π", "Theta": "Θ"})
SYMBOLS = {"dagger": "†", "ddagger": "‡", "times": "×", "pm": "±", "uparrow": "↑", "downarrow": "↓",
           "rightarrow": "→", "to": "→", "infty": "∞", "leq": "≤", "geq": "≥", "approx": "≈", "checkmark": "✓", "cdot": "·", "sim": "~"}
BR = "\x00br\x00"  # a line break inside a stacked cell, kept through html.escape
STYLE = {"textbf": "b", "underline": "u", "emph": "em", "textit": "em", "mathbf": "b"}


def braced(s, i):
    """Return (content, end) of the brace group opening at s[i] == '{'."""
    depth, j = 0, i
    while True:
        depth += {"{": 1, "}": -1}.get(s[j], 0)
        j += 1
        if depth == 0:
            return s[i + 1:j - 1], j


def math(m):
    s = m.group(1)
    s = re.sub(r"\\(mathrm|text|operatorname)\{([^{}]*)\}", r"\2", s)
    s = re.sub(r"\\([A-Za-z]+)", lambda k: GREEK.get(k.group(1), SYMBOLS.get(k.group(1), k.group(0))), s)
    s = re.sub(r"_\{([^{}]*)\}|_(\w)", lambda k: f"<sub>{k.group(1) or k.group(2)}</sub>", s)
    s = re.sub(r"\^\{([^{}]*)\}|\^(\w|†|‡)", lambda k: f"<sup>{k.group(1) or k.group(2)}</sup>", s)
    return s.replace("{", "").replace("}", "")


def inline(s, macros):
    s = re.sub(r"(?<!\\)%.*", "", s)
    s = html.escape(s, quote=False).replace(r"\&amp;", "&amp;")
    s = re.sub(r"~?\\cite[pt]?\*?(\[[^\]]*\])?\{[^}]*\}", "", s)
    s = re.sub(r"\s*\\label\{[^}]*\}", "", s)
    for name, value in macros.items():
        s = re.sub(rf"\\{name}(?![A-Za-z])(\{{\}})?", value, s)
    s = re.sub(r"\$([^$]*)\$", math, s)
    while True:  # innermost-first, so nested styles close in order
        m = re.search(r"\\(" + "|".join(STYLE) + r")\{([^{}]*)\}", s)
        if not m:
            break
        tag = STYLE[m.group(1)]
        s = s[:m.start()] + f"<{tag}>{m.group(2)}</{tag}>" + s[m.end():]
    s = re.sub(r"\\textsc\{([^{}]*)\}", r"\1", s)
    s = s.replace("---", "—").replace("--", "–").replace(r"\%", "%").replace("~", " ").replace(r"\,", " ")
    s = re.sub(r"\\(\w+)", lambda k: SYMBOLS.get(k.group(1), k.group(0)), s)
    s = re.sub(r"\s+", " ", s).strip().replace(BR, "<br>")
    if "\\" in s or "$" in s:
        sys.exit(f"tex_to_html: cannot convert, handle by hand or add a rule: {s}")
    return s


def caption(tex, macros):
    i = re.search(r"\\caption(of\{\w+\})?\{", tex).end() - 1
    body, _ = braced(tex, i)
    m = re.match(r"\s*\\textbf\{", body)
    if not m:
        return inline(body, macros)
    lead, end = braced(body, m.end() - 1)
    return f"<b>{inline(lead, macros)}</b> {inline(body[end:], macros)}"


RULES = re.compile(r"\\(toprule|midrule|bottomrule|hline)(\[[^\]]*\])?|\\cmidrule(\([lr]+\))?\{[\d-]+\}|\\addlinespace(\[[^\]]*\])?")


def rows_of(part):
    part = RULES.sub("", re.sub(r"(?m)^\s*%.*\n", "", part))
    return [r.strip() for r in re.split(r"\\\\(?:\[[^\]]*\])?", part) if r.strip()]


def row_html(r, macros, head):
    cells = []
    for k, c in enumerate(re.split(r"(?<!\\)&", r)):
        c = c.strip()
        span = re.fullmatch(r"\\multicolumn\{(\d+)\}\{[^}]*\}\{(.*)\}", c, re.S)
        text, n = (span.group(2), int(span.group(1))) if span else (c, 1)
        tag = "th" if head or k == 0 else "td"
        span_attr = f' colspan="{n}"' if n > 1 else ""
        cells.append(f"<{tag}{span_attr}>{inline(text, macros)}</{tag}>")
    return "".join(cells)


def table(tex, macros):
    m = re.search(r"\\begin\{tabular\*?\}(\{[^}]*\})?\{", tex)
    _, start = braced(tex, m.end() - 1)
    rest = tex[start:]
    while True:  # a stacked cell: a nested tabular or \makecell, its lines joined by <br>
        m = re.search(r"\\begin\{tabular\}(\[[^\]]*\])?\{(?:[^{}]|\{[^{}]*\})*\}((?:(?!\\begin\{tabular\}).)*?)\\end\{tabular\}", rest, re.S)
        if not m:
            break
        rest = rest[:m.start()] + BR.join(x.strip() for x in re.split(r"\\\\", m.group(2))) + rest[m.end():]
    while (m := re.search(r"\\makecell(\[[^\]]*\])?\{", rest)):
        inner, end = braced(rest, m.end() - 1)
        rest = rest[:m.start()] + BR.join(x.strip() for x in re.split(r"\\\\", inner)) + rest[end:]
    body = rest[:rest.index(r"\end{tabular")]
    head, _, rest = body.partition(r"\midrule") if r"\midrule" in body else ("", "", body)
    out = ['<table class="ptab">', "<thead>"] + [f"<tr>{row_html(r, macros, True)}</tr>" for r in rows_of(head)] + ["</thead>"]
    open_body = False
    for r in rows_of(rest):
        group = re.fullmatch(r"\\multicolumn\{(\d+)\}\{l\}\{(.*)\}", r, re.S)
        if group:
            out.append(("</tbody>" if open_body else "") + f'<tbody><tr class="sec"><td colspan="{group.group(1)}">{inline(group.group(2), macros)}</td></tr>')
            open_body = True
            continue
        if not open_body:
            out.append("<tbody>")
            open_body = True
        ours = r.startswith(r"\rowcolor")
        r = re.sub(r"^\\rowcolor(\[\w+\])?\{[^}]*\}", "", r).strip()
        cls = ' class="ours"' if ours else ""
        out.append(f"<tr{cls}>{row_html(r, macros, False)}</tr>")
    out += ["</tbody>", "</table>"]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["table", "caption"])
    ap.add_argument("tex")
    ap.add_argument("--macro", action="append", default=[], metavar="NAME=TEXT",
                    help="expand \\NAME to TEXT, e.g. method=Ours (repeatable)")
    a = ap.parse_args()
    macros = dict(m.split("=", 1) for m in a.macro)
    tex = open(a.tex).read()
    if a.what == "table":
        print(table(tex, macros))
    print(caption(tex, macros))


if __name__ == "__main__":
    main()
