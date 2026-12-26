"""Load an HTML page in a headless browser at several widths and report what breaks its layout.

    python3 check_page.py <page.html> [...]
    python3 check_page.py --base HEAD <page.html> [...]    only what the page adds to its version in that commit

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
  - a table header naming a cost or a time (dollars, tokens, calls, seconds): those are drawn as bars. A header that
    names a limit or a budget is a setting: put `data-setting` on that `<th>`, or on the `<table>`;
  - a heading over 80 characters, a table cell over 120, a `.card` over 300 or a float (`<figure>` or `.float`) over
    200. A card and a float are counted whole (title, bullets, notes, caption; nested tables, SVG, `<pre>` and drawings
    built from HTML, which carry role="img", left out): a limit per paragraph alone is met by splitting the text into
    more bullets or notes.
The last line is the verdict: `OK` or `FAIL: <n> problems`; the exit code is 0 or 1. With --base the problems the
older version already had are counted in one line and do not fail the page.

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
from pathlib import Path

WIDTHS = (320, 390, 600, 601, 1000, 1300, 1440, 1920)
DARK_WIDTH = 1440
TABLE_FROM = 1300
COLUMN_AT = 1920
COLUMN_MIN = 1500
WORKERS = 4  # page loads at a time

# A problem is [kind, where, text, detail]: kind and where name the line it is reported on, the texts of one line are
# listed together. One line, so the page's own script line numbers stay as they are.
PROBE = r"""<script>(()=>{const P={problems:[],column:null};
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
for(const c of wrap)add('table',place(t),c,'natural width '+nat+'px, box '+Math.round(room)+'px')}
const noted='td,th,caption,figcaption,.cap',pv=/(?<![A-Za-z_-])(?<!top )p\s*[=<>≤≥≈＝＜＞]\s*(?:0?\.\d+|[01](?![\d.])|\d(?:\.\d+)?\s*[×xe])/g;
for(const el of document.querySelectorAll(noted)){if(el.parentElement.closest(noted))continue;const s=flat(el);
if(el.tagName==='TH'&&/^p(?:[ -]?values?| ?值)?$/i.test(s))add('p value',place(el),s,'');
for(const m of s.matchAll(pv))add('p value',place(el),s.slice(Math.max(0,m.index-12),m.index+m[0].length),'')}
const cost=/美元|\$|＄|卡秒|卡时|秒|token|用时|耗时|延迟|费用|花费|成本|调用(?:次数|数|量)?(?=$|[（(，,↓])|\b(?:costs?|USD|seconds?|minutes?|hours?|latency|calls?)\b/i;
for(const h of document.querySelectorAll('th'))if(!h.closest('[data-setting]')&&cost.test(flat(h)))add('cost or time column',place(h.closest('table')),said(h),'');
for(const [sel,max] of [['h1,h2,h3,h4,h5,h6',80],['td,th',120],['.card',300],['figure,.float',200]])for(const el of document.querySelectorAll(sel)){
const own=el.cloneNode(true);own.querySelectorAll('table,svg,pre,[role=img]').forEach(x=>x.remove());const n=flat(own).length;
if(n>max)add('text too long',place(el),(sel==='.card'?'card':el.tagName.toLowerCase())+' '+n+' of '+max,'')}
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


def probe(chrome, src, base, copy, width, theme):
    tag = PROBE.replace("<script>", f'<script data-theme="{theme}">', 1)
    m = re.search(r"<head[^>]*>", src, re.IGNORECASE)
    src = src[:m.end()] + base + tag + src[m.end():] if m else base + tag + src
    copy.write_text(src, encoding="utf-8")
    cmd = [chrome, "--headless", "--no-sandbox", "--hide-scrollbars", "--disable-gpu", f"--window-size={width},1000",
           "--virtual-time-budget=10000", f"--blink-settings=preferredColorScheme={0 if theme == 'dark' else 1}",
           "--dump-dom", copy.as_uri()]
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=180).stdout
    m = re.search(r'<script type="application/json" id="__check_page">(.*?)</script>', out, re.DOTALL)
    if not m:
        return {"problems": [["script or resource error", "the probe never reported (the page did not finish loading)", "", ""]]}
    return json.loads(m.group(1))


# What a line says about the texts it lists, and what to do. The kinds in ONCE do not depend on the width.
SAYS = {"table": "{} header or row-label cells wrap", "SVG text painted black": "{} labels",
        "p value": "{} in cells or captions; the value stays on the result page",
        "cost or time column": "{} headers; draw it as bars, or mark a limit with data-setting",
        "text too long": "{} headings, cells, cards or figures over the limit in characters; cut the text, do not split it"}
ONCE = ("p value", "cost or time column", "text too long")


def check(chrome, src, folder):
    """the page's problems as a Counter of (kind, where, text, at), {problem: (label, detail)}, and the column's box;
    where is the id of the section or figure when it has one, so a renumbered table is still the same table"""
    runs = [(w, "light") for w in WIDTHS] + [(DARK_WIDTH, "dark")]
    base = f'<base href="{folder.as_uri()}/">'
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
            if (kind in ONCE and at != f"{COLUMN_AT}px" or kind == "table" and width < TABLE_FROM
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
    a = ap.parse_args()
    chrome = browser()
    total = 0
    for p in a.pages:
        page = p.resolve()
        older = version(page, a.base) if a.base else None
        found, details, column = check(chrome, page.read_text(encoding="utf-8"), page.parent)
        if column:
            print(f"{p}: prose column at {COLUMN_AT}px: {column[1]}px, gutters {column[0]}px left and {column[2]}px right")
        had = check(chrome, older, page.parent)[0] if older is not None else Counter()
        new, old = list(lines(found - had, details)), list(lines(found & had, details))
        for line in new + ([f"{len(old)} problems already in {a.base}"] if old else []):
            print(f"{p}: {line}")
        total += len(new)
    print(f"FAIL: {total} {'new ' if a.base else ''}problems" if total else "OK")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
