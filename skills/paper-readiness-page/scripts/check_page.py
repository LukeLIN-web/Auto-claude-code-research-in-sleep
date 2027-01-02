"""Load an HTML page in a headless browser at several widths and report what breaks its layout.

    python3 check_page.py <page.html> [...]
    python3 check_page.py --base HEAD <page.html> [...]    only what the page adds to its version in that commit
    python3 check_page.py --floats <page.html>             no check: every heading, card and float with its lines in the
                                                           file, its length against the limit, its id and its title
    python3 check_page.py --shot ID [--shot ID] <page.html>    no check: pictures of that element at 1440 and 390 px and in
                                                           the dark theme, in a new temporary folder; prints the paths
    --floats or --shot together with --base                does that, then the check against the commit

For each page, at 320, 390, 600, 601, 1000, 1300, 1440 and 1920 px in the light theme, and at 1440 px in the
dark theme, it reports:
  - script errors and resources that failed to load;
  - an element whose right edge passes the viewport, or that scrolls sideways itself (outermost one only);
  - from 1300 px up, a table with a header or row-label cell that wraps (a `<br>` or a block of its own is not a wrap), with the
    table's natural width (`width: max-content`) against the box it sits in;
  - at 1920 px, the width of the prose column (the span of the page's <p> elements) and the gutters beside it; a
    column under 1500 px is a problem;
  - in the dark theme, SVG text painted black (a fill the stylesheet never reached);
  - a p value in a table cell, a header or a caption (`caption`, `figcaption`, `.cap`);
  - a caption that names a panel by its position (左图, right panel): on a phone the panels stack;
  - a table header naming a cost or a time (dollars, tokens, calls, seconds): those are drawn as bars. A header that
    names a limit or a budget is a setting: put `data-setting` on that `<th>`, or on the `<table>`;
  - a heading over 80 characters, a table cell over 120, a `.card` over 300 or a float (`<figure>` or `.float`) over
    200. A card and a float are counted whole (title, bullets, notes, caption; nested tables, SVG, `<pre>`, a `<details>`
    that loads closed and drawings built from HTML, which carry role="img", left out): a limit per paragraph alone is
    met by splitting the text into more bullets or notes. A table row that opens with a cite key (`<code class="key">`,
    a page of bibliography links) is not counted: its long cell is another paper's title.
The last line is the verdict: `OK` or `FAIL: <n> problems`; the exit code is 0 or 1. With --base the problems the
older version already had do not fail the page; one line lists them by kind, with where each one is.

Browser: $CHROME, else `chrome-headless-shell` on PATH, else the newest one Playwright or HyperFrames installed
under ~/.cache/ms-playwright/. Needs no Python package.
"""

import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path

WIDTHS = (320, 390, 600, 601, 1000, 1300, 1440, 1920)
DARK_WIDTH = 1440
TABLE_FROM = 1300
COLUMN_AT = 1920
COLUMN_MIN = 1500
WORKERS = 4  # page loads at a time
SHOTS = (("desktop", 1440, "light"), ("phone", 390, "light"), ("dark", 1440, "dark"))

# A problem is [kind, where, text, detail]: kind and where name the line it is reported on, the texts of one line are
# listed together. One line, so the page's own script line numbers stay as they are.
PROBE = r"""<script>(()=>{const P={problems:[],column:null,outline:[]};
const add=(...p)=>P.problems.push(p);const T=document.currentScript.dataset.theme;
document.documentElement.dataset.theme=T;
addEventListener('error',e=>{const t=e.target;const E='script or resource error';
if(t&&t!==window&&(t.src||t.href))add(E,'failed to load '+(t.src||t.href),'','');else add(E,e.message||'error','',e.lineno?'line '+e.lineno:'')},true);
addEventListener('unhandledrejection',e=>add('script or resource error','unhandled rejection: '+e.reason,'',''));
addEventListener('load',async()=>{await document.fonts.ready;await new Promise(r=>setTimeout(r,100));
const W=document.documentElement.clientWidth,hit=[];
const name=el=>el.tagName.toLowerCase()+(el.id?'#'+el.id:'')+(typeof el.className==='string'&&el.className.trim()?'.'+el.className.trim().split(/\s+/).join('.'):'');
const flat=el=>(el.textContent||'').replace(/\s+/g,' ').trim(),said=el=>flat(el).slice(0,50);
const place=el=>{const s=el.closest('section,figure,[id]');return(s&&s.id?'#'+s.id+' ':'')+said(el.querySelector('caption')||(s&&s.querySelector('.kicker,.cap,h2,h3'))||el)};
for(const el of document.body.querySelectorAll('*')){if(el.parentElement.closest('svg')||hit.some(h=>h.contains(el)))continue;
const r=el.getBoundingClientRect();if(!r.width)continue;const x=getComputedStyle(el).overflowX;
if(r.right>W+1){hit.push(el);add('past the viewport',name(el)+' "'+said(el)+'"','','reaches '+Math.round(r.right)+'px')}
else if((x==='auto'||x==='scroll')&&el.scrollWidth>el.clientWidth+1){hit.push(el);add('past the viewport',name(el)+' "'+said(el)+'"','','scrolls sideways ('+el.scrollWidth+' in '+el.clientWidth+'px)')}}
const wraps=c=>{const w0=c.getBoundingClientRect().width,old=c.style.whiteSpace;c.style.whiteSpace='nowrap';
const w1=c.getBoundingClientRect().width;c.style.whiteSpace=old;return w1>w0+1};
for(const t of document.querySelectorAll('table')){
const cells=new Set([...t.querySelectorAll('th')]);for(const b of t.tBodies)for(const row of b.rows)if(row.cells[0])cells.add(row.cells[0]);
const wrap=[...cells].filter(wraps).map(said);if(!wrap.length)continue;
const box=t.parentElement,cs=getComputedStyle(box);const room=box.clientWidth-parseFloat(cs.paddingLeft)-parseFloat(cs.paddingRight);
const c=t.cloneNode(true);c.style.cssText+=';width:max-content;max-width:none;position:absolute;visibility:hidden;left:0;top:0';
box.appendChild(c);const nat=Math.ceil(c.getBoundingClientRect().width);c.remove();
for(const c of wrap)add('wrapped cell',place(t),c,'natural width '+nat+'px, box '+Math.round(room)+'px')}
const noted='td,th,caption,figcaption,.cap',pv=/(?<![A-Za-z_-])(?<!top )p\s*[=<>≤≥≈＝＜＞]\s*(?:0?\.\d+|[01](?![\d.])|\d(?:\.\d+)?\s*[×xe])/g;
for(const el of document.querySelectorAll(noted)){if(el.parentElement.closest(noted))continue;const s=flat(el);
if(el.tagName==='TH'&&/^p(?:[ -]?values?| ?值)?$/i.test(s))add('p value',place(el),s,'');
for(const m of s.matchAll(pv))add('p value',place(el),s.slice(Math.max(0,m.index-12),m.index+m[0].length),'')}
const caps='caption,figcaption,.cap',side=/左图|右图|(?<!以)上图|下图|\b(?:left|right|top|bottom) panel\b/gi;
for(const el of document.querySelectorAll(caps)){if(el.parentElement.closest(caps))continue;const s=flat(el);
for(const m of s.matchAll(side))add('panel named by position',place(el),s.slice(Math.max(0,m.index-12),m.index+m[0].length),'')}
const cost=/美元|\$|＄|卡秒|卡时|秒|token|用时|耗时|延迟|费用|花费|成本|调用(?:次数|数|量)?(?=$|[（(，,↓])|\b(?:costs?|USD|seconds?|minutes?|hours?|latency|calls?)\b/i;
for(const h of document.querySelectorAll('th'))if(!h.closest('[data-setting]')&&cost.test(flat(h)))add('cost or time column',place(h.closest('table')),said(h),'');
for(const [sel,max] of [['h1,h2,h3,h4,h5,h6',80],['td,th',120],['.card',300],['figure,.float',200]])for(const el of document.querySelectorAll(sel)){
if(el.matches('tr:has(>:first-child>code.key)>*'))continue;
const own=el.cloneNode(true);own.querySelectorAll('table,svg,pre,details:not([open]),[role=img]').forEach(x=>x.remove());const n=flat(own).length;
const what=sel==='.card'?'card':el.tagName.toLowerCase();
if(sel!=='td,th'&&(sel[0]!=='h'||!el.closest('.card,figure,.float')))P.outline.push([el.dataset.lines||'',what,n,max,el.id,said(el.querySelector('.kicker,h1,h2,h3,h4,caption,figcaption')||el)]);
if(n>max)add('text too long',place(el),what+' '+n+' of '+max,'')}
const ps=[...document.querySelectorAll('p')].map(p=>p.getBoundingClientRect()).filter(r=>r.width>0);
if(ps.length){const l=Math.min(...ps.map(r=>r.left)),r=Math.max(...ps.map(r=>r.right));P.column=[Math.round(l),Math.round(r-l),Math.round(W-r)]}
for(const s of document.querySelectorAll('svg text'))if(getComputedStyle(s).fill==='rgb(0, 0, 0)')add('SVG text painted black',place(s),said(s),'');
const o=document.createElement('script');o.type='application/json';o.id='__check_page';o.textContent=JSON.stringify(P).replace(/</g,'\\u003c');document.body.appendChild(o)})})();</script>""".replace("\n", "")


def browser():
    found = os.environ.get("CHROME") or shutil.which("chrome-headless-shell")
    if not found:
        hits = glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-*/chrome-headless-shell"))
        hits.sort(key=lambda p: int(re.search(r"chromium_headless_shell-(\d+)", p).group(1)))
        found = hits[-1] if hits else None
    if not found:
        sys.exit("no headless Chrome: set $CHROME, or install one (`npx playwright install chromium-headless-shell`)")
    return found


def load(chrome, src, copy, width, theme, script, *flags, height=1000):
    """open the page with this script added at the top of its head; what Chrome prints"""
    tag = script.replace("<script>", f'<script data-theme="{theme}">', 1)
    m = re.search(r"<head[^>]*>", src, re.IGNORECASE)
    copy.write_text(src[:m.end()] + tag + src[m.end():] if m else tag + src, encoding="utf-8")
    cmd = [chrome, "--headless", "--no-sandbox", "--hide-scrollbars", "--disable-gpu", f"--window-size={width},{height}",
           "--virtual-time-budget=10000", f"--blink-settings=preferredColorScheme={0 if theme == 'dark' else 1}",
           *flags, copy.as_uri()]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=180).stdout


def base_tag(page):
    """the page is opened as a copy elsewhere; this makes its relative links resolve where the page itself is"""
    return f'<base href="{page.parent.as_uri()}/">'


def probe(chrome, src, base, copy, width, theme):
    out = load(chrome, src, copy, width, theme, base + PROBE, "--dump-dom")
    m = re.search(r'<script type="application/json" id="__check_page">(.*?)</script>', out, re.DOTALL)
    if not m:
        return {"problems": [["script or resource error", "the probe never reported (the page did not finish loading)", "", ""]]}
    return json.loads(m.group(1))


class Lines(HTMLParser):
    """finds the headings, cards and floats of a source and the lines each one spans"""

    def __init__(self, src):
        super().__init__()
        self.open, self.spans = [], []
        self.feed(src)

    def handle_starttag(self, tag, attrs):
        classes = (dict(attrs).get("class") or "").split()
        wanted = re.fullmatch(r"h[1-6]|figure", tag) or "card" in classes or "float" in classes
        self.open.append((tag, self.getpos(), wanted))

    def handle_endtag(self, tag):
        for i in range(len(self.open) - 1, -1, -1):
            if self.open[i][0] == tag:
                (line, column), wanted = self.open[i][1:]
                del self.open[i:]
                if wanted:
                    self.spans.append((line, column + 1 + len(tag), self.getpos()[0]))
                return


def outline(chrome, page):
    """one line per heading, card and float, in the order of the file; one a script builds has no lines and comes last"""
    src = page.read_text(encoding="utf-8")
    rows = src.split("\n")
    for line, at, end in sorted(Lines(src).spans, reverse=True):
        rows[line - 1] = rows[line - 1][:at] + f' data-lines="{line}-{end}"' + rows[line - 1][at:]
    with tempfile.TemporaryDirectory() as tmp:
        result = probe(chrome, "\n".join(rows), base_tag(page), Path(tmp, "page.html"), 1440, "light")
    found = result.get("outline") or sys.exit(f"{page}: no heading, card or float found")
    for lines_, what, n, limit, id_, title in sorted(found, key=lambda f: int(f[0].partition("-")[0] or 10**9)):
        yield f"{lines_ or 'built by a script'}  {what}{'#' + id_ if id_ else ''}  {n} of {limit}{' OVER' if n > limit else ''}  {title}"


# moves the page up until the element is at the top of the window and writes down its height; the picture is then the
# window. Not by scrolling: a headless screenshot of a scrolled page comes out blank.
RAISE = r"""<script>(()=>{const T=document.currentScript.dataset.theme;document.documentElement.dataset.theme=T;
addEventListener('load',async()=>{await document.fonts.ready;const el=document.getElementById(ID);const r=el&&el.getBoundingClientRect();
if(el)document.documentElement.style.marginTop=12-r.top+'px';
document.documentElement.dataset.shot=el?Math.ceil(r.height)+24:0})})();</script>""".replace("\n", "")


def shoot(chrome, page, wanted, folder):
    """a picture of the element with this id in each of SHOTS; yields the paths"""
    src, script = page.read_text(encoding="utf-8"), base_tag(page) + RAISE.replace("ID", json.dumps(wanted))
    for name, width, theme in SHOTS:
        copy, picture = folder / "page.html", folder / f"{wanted}-{name}.png"
        m = re.search(r'<html[^>]* data-shot="(\d+)"', load(chrome, src, copy, width, theme, script, "--dump-dom"))
        if not m or m[1] == "0":
            sys.exit(f"{page}: no element with id {wanted}; --floats lists the ids")
        load(chrome, src, copy, width, theme, script, f"--screenshot={picture}", "--force-device-scale-factor=2", height=m[1])
        copy.unlink()
        yield picture


# What a line says about the texts it lists, and what to do. The kinds in ONCE do not depend on the width.
SAYS = {"wrapped cell": "{} header or row-label cells wrap", "SVG text painted black": "{} labels",
        "p value": "{} in cells or captions; the value stays on the result page",
        "panel named by position": "{} in captions; name the panel by what it measures",
        "cost or time column": "{} headers; show the cost figure of the paper's draft, else draw bars; mark a limit with data-setting",
        "text too long": "{} headings, cells, cards or figures over the limit in characters; cut the text, do not split it"}
ONCE = ("p value", "panel named by position", "cost or time column", "text too long")


def check(chrome, src, base):
    """the page's problems as a Counter of (kind, where, text, at), {problem: (label, detail)}, and the column's box;
    where is the id of the section or figure when it has one, so a renumbered table is still the same table"""
    runs = [(w, "light") for w in WIDTHS] + [(DARK_WIDTH, "dark")]
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(WORKERS) as pool:
        results = list(pool.map(lambda r: probe(chrome, src, base, Path(tmp, f"{r[0]}-{r[1]}.html"), *r), runs))
    found, details, column = Counter(), {}, None
    for (width, theme), result in zip(runs, results):
        at = f"{width}px" + (" dark" if theme == "dark" else "")
        if width == COLUMN_AT and result.get("column"):
            column = result["column"]
            if column[1] < COLUMN_MIN:
                result["problems"].append(["prose column", f"under {COLUMN_MIN}px", "", f"{column[1]}px"])
        for kind, where, text, detail in result["problems"]:
            if (kind in ONCE and at != f"{COLUMN_AT}px" or kind == "wrapped cell" and width < TABLE_FROM
                    or kind == "SVG text painted black" and theme != "dark"):
                continue
            key = (kind, where.split(" ")[0] if where[0:1] == "#" else where, text, "" if kind in ONCE else at)
            found[key] += 1
            details.setdefault(key, (where, detail))
    return found, details, column


def lines(found, details):
    """one line per (kind, where)"""
    groups = {}
    for key in found:
        groups.setdefault(key[:2], []).append(key)
    for (kind, _), keys in groups.items():
        label, detail = details[keys[0]]
        line = f"{kind}: {label}"
        texts, ats = list(dict.fromkeys(k[2] for k in keys)), list(dict.fromkeys(k[3] for k in keys))
        if kind in SAYS:
            n = max(sum(found[k] for k in keys if k[3] == at) for at in ats)
            line += f": {SAYS[kind].format(n)} ({' | '.join(texts[:3])}{' | …' if len(texts) > 3 else ''})"
        if detail:
            line += f": {detail}"
        yield line + (f" (at {', '.join(ats)})" if ats[0] else "")


def by_kind(found, details):
    """every (kind, where) on one line: `text too long (#tab1, #tab3), prose column (under 1500px: 1257px)`"""
    places = {}
    for key in found:
        where = f"{key[1]}: {details[key][1]}" if key[0] == "prose column" else key[1]
        where = where if len(where) <= 40 else where[:39] + "…"
        places.setdefault(key[0], {})[key[1]] = where
    return ", ".join(f"{kind} ({', '.join(at.values())})" for kind, at in places.items())


def version(page, rev):
    """the page's text in that commit, or None where the commit has no such page"""
    git = ["git", "-C", str(page.parent)]
    if subprocess.run([*git, "rev-parse", "--verify", "--quiet", rev + "^{commit}"], capture_output=True).returncode:
        sys.exit(f"{page}: its repository has no commit {rev}")
    shown = subprocess.run([*git, "show", f"{rev}:./{page.name}"], capture_output=True, encoding="utf-8")
    return None if shown.returncode else shown.stdout


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pages", nargs="+", type=Path)
    ap.add_argument("--base", metavar="REV", help="report only what the page adds to its version in this commit")
    ap.add_argument("--floats", action="store_true", help="list the page's headings, cards and floats; no check without --base")
    ap.add_argument("--shot", metavar="ID", action="append", help="save pictures of this element; no check without --base")
    a = ap.parse_args()
    chrome = browser()
    for page in (p.resolve() for p in a.pages):
        if a.floats:
            print(*outline(chrome, page), sep="\n")
        if a.shot:
            folder = Path(tempfile.mkdtemp(prefix="check_page-"))
            print(*(picture for wanted in a.shot for picture in shoot(chrome, page, wanted, folder)), sep="\n")
    if (a.floats or a.shot) and not a.base:
        return 0
    total = 0
    for p in a.pages:
        page = p.resolve()
        older = version(page, a.base) if a.base else None
        found, details, column = check(chrome, page.read_text(encoding="utf-8"), base_tag(page))
        if column:
            print(f"{p}: prose column at {COLUMN_AT}px: {column[1]}px, gutters {column[0]}px left and {column[2]}px right")
        had = check(chrome, older, base_tag(page))[0] if older is not None else Counter()
        new, old = list(lines(found - had, details)), found & had
        for line in new + ([f"{len(list(lines(old, details)))} problems already in {a.base}: {by_kind(old, details)}"] if old else []):
            print(f"{p}: {line}")
        total += len(new)
    print(f"FAIL: {total} {'new ' if a.base else ''}problems" if total else "OK")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
