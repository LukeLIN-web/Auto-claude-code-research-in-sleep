"""List every float (figure, table, algorithm) of LaTeX papers: where it sits, how it is drawn, and its caption.

    python3 floats.py paper1.tex paper2.tex ...          one block per paper, captions cut at 330 characters
    python3 floats.py --full main.tex                    whole captions
    python3 floats.py --tsv *.tex > floats.tsv           one row per float, for counting

Feed it a single flattened source (what arxiv-to-prompt prints) or a draft's main.tex: \\input and \\include are
followed as LaTeX does, relative to the main file's directory (then to the including file's). Comments, comment
environments and \\iffalse blocks are dropped first. A float after \\appendix (or \\maketitlesupplementary) is marked
APP, the rest MAIN. "drawn" names the graphics files, or tikz / pgfplots when the picture is drawn in the source; for a
figure whose caption does not say what is plotted, open the graphics file or the pgfplots code.
"""

import argparse
import re
from pathlib import Path

ENVS = r"figure\*?|table\*?|teaserfigure|wrapfigure|wraptable|algorithm\*?|SCfigure\*?|SCtable\*?"
FLOAT = re.compile(rf"\\begin\{{({ENVS})\}}(.*?)\\end\{{\1\}}", re.DOTALL)
INPUT = re.compile(r"\\(?:input|include)\{([^}]+)\}")
COMMENT = re.compile(r"(?<!\\)%.*")
DEAD = re.compile(r"\\begin\{comment\}.*?\\end\{comment\}|\\iffalse\b.*?\\fi\b", re.DOTALL)
CAPTION = re.compile(r"\\caption(?:of\{(\w+)\*?\}|\*)?\s*(?:\[[^\]]*\])?\s*(?=\{)")
SUB = re.compile(r"\\begin\{(subfigure|subtable)\*?\}.*?\\end\{\1\*?\}", re.DOTALL)
APPENDIX = re.compile(r"\\appendix\b|\\begin\{appendi(?:x|ces)\}|\\maketitlesupplementary\b")


def source(path, root=None, seen=None):
    """The file's text with comments dropped and every \\input / \\include replaced by the named file's text."""
    seen = seen if seen is not None else set()
    path = path.resolve()
    root = root or path.parent
    if path in seen:
        return ""
    seen.add(path)
    text = DEAD.sub("", COMMENT.sub("", path.read_text(errors="ignore")))

    def expand(m):
        name = m.group(1).strip()
        for base in (root, path.parent):
            for cand in (base / name, base / f"{name}.tex"):
                if cand.is_file():
                    return source(cand, root, seen)
        return m.group(0)

    return INPUT.sub(expand, text)


def braced(text, i):
    """The brace-balanced argument that opens at text[i], whitespace collapsed."""
    depth = 0
    for k in range(i, len(text)):
        depth += {"{": 1, "}": -1}.get(text[k], 0)
        if depth == 0:
            return re.sub(r"\s+", " ", text[i + 1:k]).strip()
    return ""


def describe(body, where, env):
    """One item per caption in body (side-by-side floats carry one each; a subfigure's own caption does not count)."""
    gfx = [Path(g).name for g in re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", body)]
    if "\\begin{axis}" in body or "\\addplot" in body:
        gfx.append("pgfplots")
    elif "tikzpicture" in body:
        gfx.append("tikz")
    if "\\begin{tabular" in body:
        gfx.append("tabular")
    panels = len(re.findall(r"\\begin\{subfigure\}|\\subfloat|\\begin\{minipage\}|\\subcaptionbox", body))
    base = {"where": where, "env": env, "drawn": ",".join(gfx), "panels": panels}
    text = SUB.sub("", body)
    caps = list(CAPTION.finditer(text))
    if not caps:
        return [base | {"label": re.findall(r"\\label\{([^}]+)\}", text)[:1], "caption": ""}]
    ends = [c.start() for c in caps[1:]] + [len(text)]
    out = []
    for c, end in zip(caps, ends):
        label = re.findall(r"\\label\{([^}]+)\}", text[c.end():end])[:1]
        if not label and len(caps) == 1:
            label = re.findall(r"\\label\{([^}]+)\}", text)[:1]
        out.append(base | {"env": f"{c.group(1)}(captionof)" if c.group(1) else env,
                           "label": label, "caption": braced(text, c.end())})
    return out


def floats(path):
    """Every float in source order. A \\captionof outside a float environment (a figure set in \\twocolumn[...] or a
    minipage) counts as a float of its own, drawn from the text since the previous float."""
    text = source(Path(path))
    m = APPENDIX.search(text)
    appendix = m.start() if m else len(text)
    spans = [(m.start(), m.end(), describe(m.group(2), "APP" if m.start() > appendix else "MAIN", m.group(1)))
             for m in FLOAT.finditer(text)]
    for m in CAPTION.finditer(text):
        if not m.group(1) or any(a <= m.start() < b for a, b, _ in spans):
            continue
        start = max([b for _, b, _ in spans if b <= m.start()] + [m.start() - 6000, 0])
        item = describe(text[start:m.start()], "APP" if m.start() > appendix else "MAIN", f"{m.group(1)}(captionof)")[0]
        item["caption"] = braced(text, m.end())
        item["label"] = re.findall(r"\\label\{([^}]+)\}", text[m.end():m.end() + 3000])[:1]
        spans.append((m.start(), m.end(), [item]))
    for _, _, items in sorted(spans, key=lambda s: s[0]):
        yield from items


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("tex", nargs="+")
    ap.add_argument("--full", action="store_true", help="print whole captions")
    ap.add_argument("--tsv", action="store_true", help="one tab-separated row per float")
    args = ap.parse_args()
    if args.tsv:
        print("paper\twhere\tenv\tdrawn\tpanels\tlabel\tcaption")
    for p in args.tex:
        name = Path(p).stem
        if not args.tsv:
            print(f"##### {name}")
        for f in floats(p):
            label = f["label"][0] if f["label"] else ""
            if args.tsv:
                print("\t".join([name, f["where"], f["env"], f["drawn"], str(f["panels"]), label, f["caption"]]))
                continue
            cap = f["caption"] if args.full else f["caption"][:330]
            print(f"[{f['where']}] {f['env']:9s} drawn={f['drawn'][:80]} panels={f['panels']} {label}")
            print(f"     {cap}")


if __name__ == "__main__":
    main()
