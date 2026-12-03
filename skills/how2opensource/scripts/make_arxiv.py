#!/usr/bin/env python3
"""Build the arXiv source package of a paper from a git ref of its LaTeX repo.

    make_arxiv.py <tex repo> <build dir> --out DIR [--ref REF] [--name NAME] [--main main.tex]
                  [--swap OLD NEW]... [--front-matter FILE] [--notes a,b] [--leak REGEX]

Writes DIR/arxiv.tar.gz (the upload) and DIR/NAME.pdf (what arXiv should produce); the builds stay in
<build dir>, which is wiped first. TeX Live (latexmk, pdflatex, bibtex) and poppler (pdftotext, pdfinfo)
are taken from PATH. The tex repo is never written to.

arXiv publishes the TeX source, so the package is the paper at REF with nothing else in it:
  * the tree of REF (a frozen submission tag, say), not the working tree;
  * main.tex: \\pdfoutput=1 first; each --swap OLD NEW replaces the one occurrence of OLD (review mode ->
    preprint mode); --front-matter replaces the \\author{...} group with that file's text (the author
    block, plus any \\AddToHook lines that put a footnote or a link into the abstract); nothing else changes;
  * every TeX comment removed; annotation macros (--notes, plus todo and TODO) whose definition nothing
    uses removed, and a used one stops the build;
  * only the files the compile reads, plus main.bbl (the .bib stays out);
  * a figure PDF named like a .tex beside it gets a _fig suffix and its \\includegraphics follows
    (arXiv deletes foo.pdf beside foo.tex as a build product);
  * the package compiles on its own, and its PDF text equals that of the tree with comments kept.
It also prints the page, figure and table counts for arXiv's Comments field.
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

NOTES = ("todo", "TODO")
LEAK = r"docs/|outputs/|\w+\.py\b|First Author|Institution\d"
REVIEW_LEFTOVERS = r"Anonymous \S+ submission|CONFIDENTIAL REVIEW COPY"


def run(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, errors="replace")
    if r.returncode:
        sys.exit(f"{' '.join(map(str, cmd))} failed in {cwd}\n{r.stdout[-3000:]}\n{r.stderr[-1000:]}")
    return r.stdout


def strip_comments(text):
    out = []
    for line in text.split("\n"):
        m = re.search(r"(?<!\\)(?:\\\\)*(%)", line)
        if not m:
            out.append(line)
        elif line[:m.start(1)].strip():       # code, then a comment: keep the % that eats the line end
            out.append(line[:m.start(1)] + "%")
    return "\n".join(out)                     # a line that is only a comment is dropped whole


def group_end(text, i):
    """Index just past the brace group opening at text[i], skipping escapes and comments."""
    depth = 0
    while i < len(text):
        c = text[i]
        if c == "\\":
            i += 2
            continue
        if c == "%":
            i = text.index("\n", i)
            continue
        depth += (c == "{") - (c == "}")
        i += 1
        if depth == 0:
            return i
    sys.exit("unbalanced \\author{...} group")


def edit_main(main, swaps, front):
    text = main.read_text()
    for old, new in swaps:
        if text.count(old) != 1:
            sys.exit(f"--swap: {old!r} occurs {text.count(old)} times in {main.name}, not once")
        text = text.replace(old, new)
    if front:
        a = text.index("\\author{")
        text = text[:a] + front.read_text().strip() + "\n" + text[group_end(text, a + len("\\author")):]
    main.write_text("\\pdfoutput=1\n" + text)


def clean(src, notes):
    texs = sorted(src.rglob("*.tex"))
    for f in texs:
        f.write_text(strip_comments(f.read_text()))
    body = "\n".join(f.read_text() for f in texs)
    for name in notes:
        define = re.compile(r"^\\(?:new|provide|renew)command\{\\%s\}.*\n" % name, re.M)
        uses = len(re.findall(r"\\%s(?![A-Za-z])" % name, body)) - len(define.findall(body))
        if uses:
            sys.exit(f"\\{name} is still used {uses} time(s) in the compiled text")
        for f in texs:
            f.write_text(define.sub("", f.read_text()))


def compile_tree(src, main, out):
    out.mkdir(parents=True)
    run(["latexmk", "-pdf", "-recorder", "-interaction=nonstopmode", f"-outdir={out}", main], src)
    return run(["pdftotext", "-layout", out / Path(main).with_suffix(".pdf"), "-"], src)


def rename_figure_pdfs(pkg):
    texs = sorted(pkg.rglob("*.tex"))
    for pdf in sorted(pkg.rglob("*.pdf")):
        if not pdf.with_suffix(".tex").exists():
            continue
        new = pdf.with_name(pdf.stem + "_fig.pdf")
        if new.exists() or new.with_suffix(".tex").exists():
            sys.exit(f"cannot rename {pdf.relative_to(pkg)}: {new.name} is taken")
        old_ref, new_ref = "{%s}" % pdf.relative_to(pkg), "{%s}" % new.relative_to(pkg)
        hits = [t for t in texs if old_ref in t.read_text()]
        if not hits:
            sys.exit(f"{pdf.relative_to(pkg)} sits beside its .tex but no \\includegraphics{old_ref} names it")
        for t in hits:
            t.write_text(t.read_text().replace(old_ref, new_ref))
        pdf.rename(new)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("repo", type=Path)
    p.add_argument("build", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--ref", default="HEAD")
    p.add_argument("--name", default="arxiv")
    p.add_argument("--main", default="main.tex")
    p.add_argument("--swap", nargs=2, action="append", default=[], metavar=("OLD", "NEW"))
    p.add_argument("--front-matter", type=Path)
    p.add_argument("--notes", default="")
    p.add_argument("--leak")
    a = p.parse_args()
    repo, out, final = a.repo.resolve(), a.build.resolve(), a.out.resolve()
    stem = Path(a.main).stem
    notes = NOTES + tuple(n for n in a.notes.split(",") if n)
    leak = re.compile(LEAK + ("|" + a.leak if a.leak else ""))
    if out.exists():
        shutil.rmtree(out)
    plain, full, pkg = out / "src_unstripped", out / "src_stripped", out / "arxiv"
    tree = subprocess.run(["git", "-C", repo, "archive", a.ref], capture_output=True, check=True).stdout
    for d in (plain, full):
        d.mkdir(parents=True)
        subprocess.run(["tar", "-x", "-C", d], input=tree, check=True)
        edit_main(d / a.main, a.swap, a.front_matter)
    clean(full, notes)
    text_plain = compile_tree(plain, a.main, out / "build_unstripped")
    text_full = compile_tree(full, a.main, out / "build_stripped")

    # the package: what the compile read from the tree, plus the .bbl
    read = set()
    for line in (out / "build_stripped" / f"{stem}.fls").read_text().splitlines():
        if line.startswith("INPUT "):
            f = (full / line[6:]).resolve()
            if f.is_file() and full in f.parents:
                read.add(f.relative_to(full))
    for rel in sorted(read):
        (pkg / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(full / rel, pkg / rel)
    shutil.copy2(out / "build_stripped" / f"{stem}.bbl", pkg / f"{stem}.bbl")
    rename_figure_pdfs(pkg)
    build = out / "build_arxiv"
    build.mkdir()
    for _ in range(3):
        run(["pdflatex", "-interaction=nonstopmode", f"-output-directory={build}", a.main], pkg)
    pdf = build / f"{stem}.pdf"
    text_pkg = run(["pdftotext", "-layout", pdf, "-"], pkg)

    problems = []
    if text_plain != text_full:
        problems.append("stripping comments changed the PDF text")
    if text_full != text_pkg:
        problems.append("the package's PDF text differs from the full tree's")
    if "??" in text_pkg:
        problems.append("unresolved reference (??) in the PDF")
    if m := re.search(REVIEW_LEFTOVERS, text_pkg):
        problems.append(f"review-mode text in the PDF: '{m.group()}' (missing or wrong --swap?)")
    for f in sorted(pkg.rglob("*")):
        if f.suffix in (".tex", ".bbl"):
            for n, line in enumerate(f.read_text().splitlines(), 1):
                if f.suffix == ".tex" and re.search(r"(?<!\\)(?:\\\\)*%.*\S", line):
                    problems.append(f"comment left: {f.relative_to(pkg)}:{n}")
                if f.suffix == ".tex" and (m := leak.search(line)):
                    problems.append(f"leak pattern '{m.group()}': {f.relative_to(pkg)}:{n}")
        elif f.suffix == ".pdf":
            info = run(["pdfinfo", f], pkg)
            meta = [l for l in info.splitlines() if l.split(":")[0] in ("Title", "Author", "Subject", "Keywords")]
            if meta:
                problems.append(f"PDF metadata in {f.relative_to(pkg)}: {meta}")
    final.mkdir(parents=True, exist_ok=True)
    run(["tar", "-czf", final / "arxiv.tar.gz", "-C", pkg, "."], out)
    shutil.copy2(pdf, final / f"{a.name}.pdf")

    aux = (build / f"{stem}.aux").read_text()
    pages = re.search(r"Pages:\s+(\d+)", run(["pdfinfo", pdf], pkg)).group(1)
    figures = len(re.findall(r"\\@writefile\{lof\}\{\\contentsline \{figure\}", aux))
    tables = len(re.findall(r"\\@writefile\{lot\}\{\\contentsline \{table\}", aux))
    print(f"{a.ref}: {len(read) + 1} files -> {final / 'arxiv.tar.gz'}; PDF {final / (a.name + '.pdf')}")
    print(f"Comments: {pages} pages, {figures} figures, {tables} tables")
    print(f"left out: {sorted(str(f.relative_to(full)) for f in full.rglob('*') if f.is_file() and f.relative_to(full) not in read)}")
    print("\n".join(["PROBLEMS:"] + problems) if problems else "all checks pass")
    sys.exit(bool(problems))


if __name__ == "__main__":
    main()
