"""One link per cited key of a LaTeX paper, to the page where its BibTeX is copied.

    python3 bib_links.py --tex main.tex --sources bib-sources.json --list
    python3 bib_links.py --tex main.tex --sources bib-sources.json --out page.html --title "Proj_bib links"

Cited keys come from main.tex and every file it \\input s or \\include s; the .bib files from its \\bibliography{}
unless --bib is given. A key already in a .bib needs nothing. Every other key needs an entry in the sources file,
a JSON object keyed by cite key:

    "key": "2605.10806"                                   arXiv id
    "key": {"scholar": "Exact title"}                     no arXiv version: Google Scholar search on the title
    "key": {"url": "https://...", "bibtex": "@misc{…}"}   a page that carries the BibTeX (a GitHub repo with a
                                                          CITATION.cff, a model card's Citation section); bibtex
                                                          only when no page carries one, shown for copying

An arXiv paper with more than --max-authors authors links to Google Scholar, whose BibTeX lists the first ten
authors and then "and others"; the rest link to the arXiv abstract page. Scholar's direct scholar.bib links are
signed per browser session and Scholar blocks scripted clients, so a Scholar link is a search on the title.

--list prints every cited key with its status and resolved title (for checking each title against its key) and exits
non-zero while a key is unresolved. Sources entries the .bib already covers or the paper no longer cites follow the
list, on a line that starts with STALE. --out writes the page and prints how many keys are to add, to rename and
already in the .bib, and which carry a @misc suggested in the sources file.
"""
import argparse
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ARXIV_ID = r"(?:\d{4}\.\d{4,5}|[a-z-]+(?:\.[A-Z]{2})?/\d{7})"
CITE = re.compile(r"\\[a-zA-Z]*cite[a-zA-Z]*\*?(?:\[[^\]]*\]){0,2}\{([^}]*)\}")
INPUT = re.compile(r"\\(?:input|include)\{([^}]+)\}")
SCHOLAR = "https://scholar.google.com/scholar?hl=zh-CN&q="
ATOM = {"a": "http://www.w3.org/2005/Atom"}


def tex_text(path, root, seen):
    """a .tex file with every \\input / \\include spliced in (paths relative to the main file), comments dropped"""
    if path in seen or not path.exists():
        return ""
    seen.add(path)
    text = re.sub(r"(?<!\\)%.*", "", path.read_text(encoding="utf-8", errors="ignore"))

    def splice(m):
        p = root / m.group(1).strip()
        return tex_text(p if p.suffix else p.with_suffix(".tex"), root, seen)

    return INPUT.sub(splice, text)


def cited(text):
    """key -> words before its first citation, in order of first appearance"""
    out = {}
    for m in CITE.finditer(text):
        for k in (k.strip() for k in m.group(1).split(",")):
            if k and k != "*" and k not in out:
                out[k] = " ".join(text[max(0, m.start() - 200):m.start()].split())[-80:]
    return out


def bib_entries(paths):
    """key -> arXiv id or None, for every entry of the .bib files"""
    out = {}
    for p in paths:
        for chunk in re.split(r"\n(?=\s*@)", p.read_text(encoding="utf-8", errors="ignore")):
            m = re.match(r"\s*@\w+\s*\{\s*([^,\s]+)\s*,", chunk)
            if m:
                a = re.search(r"(?:arXiv:|arxiv\.org/(?:abs|pdf)/|eprint\s*=\s*[{\"])\s*(" + ARXIV_ID + ")", chunk, re.IGNORECASE)
                out[m.group(1)] = a.group(1) if a else None
    return out


def arxiv_meta(ids):
    """arXiv id -> (title, number of authors), from the arXiv API, 50 ids a call"""
    out, ids = {}, sorted(set(ids))
    for i in range(0, len(ids), 50):
        if i:
            time.sleep(3)  # the API asks for 3 s between calls
        q = urllib.parse.urlencode({"id_list": ",".join(ids[i:i + 50]), "max_results": 50})
        feed = ET.fromstring(urllib.request.urlopen("https://export.arxiv.org/api/query?" + q, timeout=60).read())
        for e in feed.findall("a:entry", ATOM):
            aid = re.sub(r"v\d+$", "", e.find("a:id", ATOM).text.split("/abs/")[-1])
            out[aid] = (" ".join(e.find("a:title", ATOM).text.split()), len(e.findall("a:author", ATOM)))
    return out


def resolve(keys, bib, sources, max_authors):
    """one row per cited key, in key order (a citation that moves leaves the page as it was): key, status, title,
    authors, primary (label, url), backup (label, url), bibtex"""
    meta = arxiv_meta(v for k, v in sources.items() if k in keys and isinstance(v, str))
    by_arxiv = {a: k for k, a in bib.items() if a}
    rows, missing = [], []
    for k in sorted(keys, key=lambda k: (k.lower(), k)):
        src = sources.get(k)
        row = {"key": k, "title": "", "authors": "", "primary": None, "backup": None, "bibtex": ""}
        if isinstance(src, str):
            if src not in meta:
                sys.exit(f"{k}: arXiv has no paper {src}")
            row["title"], row["authors"] = meta[src]
            abs_ = ("arXiv", f"https://arxiv.org/abs/{src}")
            if row["authors"] > max_authors:
                row["primary"], row["backup"] = ("Scholar", SCHOLAR + urllib.parse.quote(row["title"])), abs_
            else:
                row["primary"] = abs_
        elif isinstance(src, dict) and "scholar" in src:
            row["title"], row["primary"] = src["scholar"], ("Scholar", SCHOLAR + urllib.parse.quote(src["scholar"]))
        elif isinstance(src, dict) and "url" in src:
            host = urllib.parse.urlparse(src["url"]).netloc
            label = {"github.com": "GitHub", "huggingface.co": "Hugging Face"}.get(host, "主页")
            row["title"], row["primary"], row["bibtex"] = src.get("title", k), (label, src["url"]), src.get("bibtex", "")
        if k in bib:
            row["status"] = "在 bib"
        elif isinstance(src, str) and src in by_arxiv:
            row["status"] = f"bib 里叫 {by_arxiv[src]}"
            row["old_key"] = by_arxiv[src]
        elif row["primary"]:
            row["status"] = "缺"
        else:
            missing.append(k)
            continue
        rows.append(row)
    return rows, missing


def grouped(rows):
    """(to add, to rename: the .bib holds the paper under another key, already in the .bib)"""
    done = [r for r in rows if r["status"] == "在 bib"]
    rename = [r for r in rows if "old_key" in r]
    return [r for r in rows if r not in done and r not in rename], rename, done


def how(row):
    """what to click on the linked page"""
    label = row["primary"][0]
    if row["bibtex"]:
        return "没有现成的，复制下面这段"
    return {"Scholar": "第一条下面「引用」→ BibTeX", "arXiv": "右栏 Export BibTeX Citation",
            "GitHub": "右栏 Cite this repository → BibTeX", "Hugging Face": "卡片末尾 Citation 一节"}.get(label, "")


CSS = """
:root{color-scheme:light dark;--gut:clamp(16px,2vw,32px);--col:100rem;--ink:light-dark(#1d1d1f,#ececf1);
--ink2:light-dark(#5b5b66,#a6a6b3);--line:light-dark(#e3e3e8,#33333b);--bg:light-dark(#fff,#16161a);
--soft:light-dark(#f4f4f7,#202027);--link:light-dark(#0a5bd3,#7fb0ff);--seen:light-dark(#8a8a95,#7a7a85);
--ok:light-dark(#2f7d4f,#6fcf97)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;padding:24px var(--gut);background:var(--bg);color:var(--ink);
font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Noto Sans CJK SC",sans-serif}
main{max-width:var(--col);margin:0 auto}
h1{font-size:22px;margin:0 0 6px}
p.lede{color:var(--ink2);margin:0 0 16px}
h2{font-size:17px;margin:24px 0 8px}
table{width:100%;border-collapse:collapse;table-layout:fixed;line-height:1.35}
th,td{text-align:left;vertical-align:top;padding:2px 8px;border-bottom:1px solid var(--line);overflow-wrap:anywhere}
th{color:var(--ink2);font-weight:600;font-size:13px}
th:nth-child(1){width:19%}th:nth-child(3){width:27%}th:nth-child(4){width:6%}
code.key{background:var(--soft);padding:0 4px;border-radius:4px;cursor:copy;font-size:13px}
code.key.copied{outline:2px solid var(--ok)}
a{color:var(--link)}a:visited{color:var(--seen)}
a.go{font-weight:600}
.how,.n{color:var(--ink2);font-size:13px}
.renamed{color:var(--ok)}
pre{background:var(--soft);padding:6px 8px;margin:4px 0 0;white-space:pre-wrap;overflow-wrap:anywhere;font-size:12px}
@media (max-width:900px){thead{display:none}table,tbody,tr,td{display:block;width:100%}
tr{border-bottom:1px solid var(--line);padding:6px 0}td{border:0;padding:1px 0}
td::before{content:attr(data-l)"：";color:var(--ink2);font-size:13px}td:empty{display:none}}
"""

JS = """
document.querySelectorAll('code.key').forEach(c => c.addEventListener('click', () => {
  navigator.clipboard.writeText(c.textContent)
    .then(() => { c.classList.add('copied'); setTimeout(() => c.classList.remove('copied'), 800); }, () => {});
}));
"""

HEAD = ["key", "论文", "去复制 BibTeX", "备用"]
SEARCH = ("A paper's reference list as a table, one row per citation key, each with a link to where its BibTeX is "
          "copied: Google Scholar, arXiv, a GitHub repository or a model card. The reader clicks a link, copies the "
          "citation and pastes it into the bibliography under the key shown. Also called a bib link list or a "
          "citation source list.")


def page(rows, title, max_authors):
    e = html.escape
    todo, rename, done = grouped(rows)

    def table(rs):
        out = ["<table><thead><tr>" + "".join(f"<th>{h}</th>" for h in HEAD) + "</tr></thead><tbody>"]
        for r in rs:
            go = ""  # a key already in the bibliography may have no source
            if r["primary"]:
                go = f'<a class="go" href="{e(r["primary"][1])}" target="_blank" rel="noopener">{e(r["primary"][0])}</a>'
                go += f' <span class="how">{e(how(r))}</span>'
            if "old_key" in r:
                go = f'<span class="renamed">bib 里已有，key 叫 {e(r["old_key"])}，改成 {e(r["key"])}</span>'
            elif r["bibtex"]:
                go += f"<pre>{e(r['bibtex'])}</pre>"
            back = f'<a href="{e(r["backup"][1])}" target="_blank" rel="noopener">{e(r["backup"][0])}</a>' if r["backup"] else ""
            n = f' <span class="n">· {r["authors"]} 位作者</span>' if r["authors"] else ""
            cells = [f'<code class="key" title="点一下复制">{e(r["key"])}</code>', e(r["title"]) + n, go, back]
            out.append("<tr>" + "".join(f'<td data-l="{h}">{c}</td>' for h, c in zip(HEAD, cells)) + "</tr>")
        return "\n".join(out + ["</tbody></table>"])

    lede = (f"点「去复制」的链接，把 BibTeX 复制进 bib，key 改成本页写的那个（点 key 就复制）。"
            f"作者超过 {max_authors} 人的走 Google Scholar（它的 BibTeX 只列前 10 位，后面写 and others），"
            f"其余走 arXiv。Scholar 的链接打开的是按标题搜的结果。")
    body = [f"<h1>{e(title.split('_', 1)[-1])}</h1>", f'<p class="lede">{e(lede)}</p>',
            f"<h2>待补 {len(todo)} 条</h2>", table(todo)]
    for name, rs in (("改名", rename), ("已在 bib", done)):
        if rs:
            body += [f"<h2>{name} {len(rs)} 条</h2>", table(rs)]
    return ("<!DOCTYPE html>\n<html lang=\"zh-CN\"><head><meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n"
            f"<title>{e(title)}</title>\n<meta name=\"claude:search\" content=\"{e(SEARCH)}\">\n"
            f"<style>{CSS}</style></head>\n<body><main>\n" + "\n".join(body)
            + f"\n</main><script>{JS}</script></body></html>\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tex", required=True, type=Path)
    ap.add_argument("--sources", required=True, type=Path)
    ap.add_argument("--bib", nargs="*", type=Path)
    ap.add_argument("--max-authors", type=int, default=10)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--title", default="bib links")
    a = ap.parse_args()

    tex = a.tex.resolve()
    text = tex_text(tex, tex.parent, set())
    keys = cited(text)
    bibs = a.bib
    if bibs is None:
        m = re.search(r"\\bibliography\{([^}]+)\}", text)
        bibs = [a.tex.parent / (b.strip() + ("" if b.strip().endswith(".bib") else ".bib"))
                for b in (m.group(1).split(",") if m else [])]
    bib = bib_entries(p for p in bibs if p.exists())
    sources = json.loads(a.sources.read_text(encoding="utf-8")) if a.sources.exists() else {}
    rows, missing = resolve(keys, bib, sources, a.max_authors)

    if a.list:
        for r in rows:
            print(f"{r['key']:24s} {r['status']:14s} {r['authors']!s:>3s}  {(r['primary'] or ('-',))[0]:12s} {r['title'][:90]}")
        for k in missing:
            print(f"{k:24s} {'UNRESOLVED':14s}       …{keys[k]}")
    stale = [k for k in sources if k in bib or k not in keys]
    if stale:
        print("STALE (delete from the sources file): " + ", ".join(stale))
    if missing:
        sys.exit(f"{len(missing)} cited keys are in neither the .bib nor the sources file: " + ", ".join(missing))
    if a.out:
        a.out.write_text(page(rows, a.title, a.max_authors), encoding="utf-8")
        todo, rename, done = grouped(rows)
        suggested = [r["key"] for r in todo if r["bibtex"]]
        print(f"wrote {a.out}: {len(todo)} to add, {len(rename)} to rename, {len(done)} already in the .bib"
              + (f"; {len(suggested)} to add with a suggested @misc: {', '.join(suggested)}" if suggested else ""))


if __name__ == "__main__":
    main()
