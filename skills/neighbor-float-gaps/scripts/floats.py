"""List every float (figure, table, algorithm) of LaTeX papers: where it sits, how it is drawn, and its caption.

    python3 floats.py paper1.tex paper2.tex ...          one block per paper, captions cut at 330 characters
    python3 floats.py --full main.tex                    whole captions
    python3 floats.py --tsv *.tex > floats.tsv           one row per float, for counting

Feed it a single flattened source (what arxiv-to-prompt prints) or a draft's main.tex: \\input and \\include are
followed as LaTeX does, relative to the main file's directory (then to the including file's). Comments are dropped first. A float after \\appendix is marked APP,
the rest MAIN. "drawn" names the graphics files, or tikz / pgfplots when the picture is drawn in the source; for a
figure whose caption does not say what is plotted, open the graphics file or the pgfplots code.
"""

import argparse
import re
from pathlib import Path

ENVS = r"figure\*?|table\*?|wrapfigure|wraptable|algorithm\*?|SCfigure\*?"
FLOAT = re.compile(rf"\\begin\{{({ENVS})\}}(.*?)\\end\{{\1\}}", re.DOTALL)
INPUT = re.compile(r"\\(?:input|include)\{([^}]+)\}")
COMMENT = re.compile(r"(?<!\\)%.*")


def source(path, root=None, seen=None):
    """The file's text with comments dropped and every \\input / \\include replaced by the named file's text."""
    seen = seen if seen is not None else set()
    path = path.resolve()
    root = root or path.parent
    if path in seen:
        return ""
    seen.add(path)
    text = COMMENT.sub("", path.read_text(errors="ignore"))

    def expand(m):
        name = m.group(1).strip()
        for base in (root, path.parent):
            for cand in (base / name, base / f"{name}.tex"):
                if cand.is_file():
                    return source(cand, root, seen)
        return m.group(0)

    return INPUT.sub(expand, text)


def braced(body, command):
    """The brace-balanced argument of the first \\command{...} in body, whitespace collapsed; '' if absent."""
    i = body.find("\\" + command)
    if i < 0:
        return ""
    j = body.find("{", i)
    depth = 0
    for k in range(j, len(body)):
        depth += {"{": 1, "}": -1}.get(body[k], 0)
        if depth == 0:
            return re.sub(r"\s+", " ", body[j + 1:k]).strip()
    return ""


def describe(body, where, env):
    gfx = [Path(g).name for g in re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", body)]
    if "\\begin{axis}" in body or "\\addplot" in body:
        gfx.append("pgfplots")
    elif "tikzpicture" in body:
        gfx.append("tikz")
    if "\\begin{tabular" in body:
        gfx.append("tabular")
    panels = len(re.findall(r"\\begin\{subfigure\}|\\subfloat|\\begin\{minipage\}|\\subcaptionbox", body))
    return {
        "where": where,
        "env": env,
        "drawn": ",".join(gfx),
        "panels": panels,
        "label": re.findall(r"\\label\{([^}]+)\}", body)[:1],
        "caption": braced(body, "caption") or braced(body, "captionof"),
    }


def floats(path):
    """Every float in source order. A \\captionof outside a float environment (a figure set in \\twocolumn[...] or a
    minipage) counts as a float of its own, drawn from the text since the previous float."""
    text = source(Path(path))
    appendix = text.find("\\appendix")

    def where(pos):
        return "APP" if 0 <= appendix < pos else "MAIN"

    spans = [(m.start(), m.end(), describe(m.group(2), where(m.start()), m.group(1))) for m in FLOAT.finditer(text)]
    for m in re.finditer(r"\\captionof\{(figure|table)\}", text):
        if any(a <= m.start() < b for a, b, _ in spans):
            continue
        start = max([b for _, b, _ in spans if b <= m.start()] + [m.start() - 6000, 0])
        item = describe(text[start:m.start()], where(m.start()), f"{m.group(1)}(captionof)")
        item["caption"] = braced("\\x" + text[m.end():], "x")  # the argument right after \captionof{figure}
        item["label"] = re.findall(r"\\label\{([^}]+)\}", text[m.end():m.end() + 3000])[:1]
        spans.append((m.start(), m.end(), item))
    for _, _, item in sorted(spans, key=lambda s: s[0]):
        yield item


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
