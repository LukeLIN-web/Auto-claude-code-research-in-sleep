"""Load an HTML page in a headless browser at several widths and report what breaks its layout.

    python3 check_page.py <page.html> [...]

For each page, at 320, 390, 600, 601, 1000, 1300, 1440 and 1920 px in the light theme, and at 1440 px in the
dark theme, it reports:
  - script errors and resources that failed to load;
  - an element whose right edge passes the viewport, or that scrolls sideways itself (outermost one only);
  - from 1300 px up, a table with a header or row-label cell that wraps (a `<br>` or a block of its own is not a wrap), with the
    table's natural width (`width: max-content`) against the box it sits in;
  - at 1920 px, the width of the prose column (the span of the page's <p> elements) and the gutters beside it;
  - in the dark theme, SVG text painted black (a fill the stylesheet never reached).
The last line is the verdict: `OK` or `FAIL: <n> problems`; the exit code is 0 or 1.

Browser: $CHROME, else `chrome-headless-shell` on PATH, else the newest one Playwright or HyperFrames installed
under ~/.cache/ms-playwright/. Needs no Python package.
"""

import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

WIDTHS = (320, 390, 600, 601, 1000, 1300, 1440, 1920)
DARK_WIDTH = 1440
TABLE_FROM = 1300
COLUMN_AT = 1920

# One line, so the page's own script line numbers stay as they are.
PROBE = """<script>(()=>{const P={errors:[],over:[],tables:[],column:null,black:0};const T=document.currentScript.dataset.theme;
document.documentElement.dataset.theme=T;
addEventListener('error',e=>{const t=e.target;P.errors.push(t&&t!==window&&(t.src||t.href)?'failed to load '+(t.src||t.href):(e.message||'error')+(e.lineno?' (line '+e.lineno+')':''))},true);
addEventListener('unhandledrejection',e=>P.errors.push('unhandled rejection: '+e.reason));
addEventListener('load',async()=>{await document.fonts.ready;await new Promise(r=>setTimeout(r,100));
const W=document.documentElement.clientWidth,hit=[];
const name=el=>el.tagName.toLowerCase()+(el.id?'#'+el.id:'')+(typeof el.className==='string'&&el.className.trim()?'.'+el.className.trim().split(/\\s+/).join('.'):'');
const said=el=>(el.textContent||'').replace(/\\s+/g,' ').trim().slice(0,50);
for(const el of document.body.querySelectorAll('*')){if(el.parentElement.closest('svg')||hit.some(h=>h.contains(el)))continue;
const r=el.getBoundingClientRect();if(!r.width)continue;const x=getComputedStyle(el).overflowX;
if(r.right>W+1){hit.push(el);P.over.push([name(el)+' "'+said(el)+'"','reaches '+Math.round(r.right)+'px'])}
else if((x==='auto'||x==='scroll')&&el.scrollWidth>el.clientWidth+1){hit.push(el);P.over.push([name(el)+' "'+said(el)+'"','scrolls sideways ('+el.scrollWidth+' in '+el.clientWidth+'px)'])}}
const wraps=c=>{const w0=c.getBoundingClientRect().width,old=c.style.whiteSpace;c.style.whiteSpace='nowrap';
const w1=c.getBoundingClientRect().width;c.style.whiteSpace=old;return w1>w0+1};
for(const t of document.querySelectorAll('table')){
const cells=new Set([...t.querySelectorAll('th')]);for(const b of t.tBodies)for(const row of b.rows)if(row.cells[0])cells.add(row.cells[0]);
const wrap=[...cells].filter(wraps).map(said);if(!wrap.length)continue;
const box=t.parentElement,cs=getComputedStyle(box);const room=box.clientWidth-parseFloat(cs.paddingLeft)-parseFloat(cs.paddingRight);
const c=t.cloneNode(true);c.style.cssText+=';width:max-content;max-width:none;position:absolute;visibility:hidden;left:0;top:0';
box.appendChild(c);const nat=Math.ceil(c.getBoundingClientRect().width);c.remove();
const sec=t.closest('section,figure,[id]');const label=(sec&&sec.id?'#'+sec.id+' ':'')+said(t.querySelector('caption')||(sec&&sec.querySelector('.kicker,.cap,h2,h3'))||t);
P.tables.push([label,wrap.length+' header or row-label cells wrap ('+wrap.slice(0,3).join(' | ')+'); natural width '+nat+'px, box '+Math.round(room)+'px'])}
const ps=[...document.querySelectorAll('p')].map(p=>p.getBoundingClientRect()).filter(r=>r.width>0);
if(ps.length){const l=Math.min(...ps.map(r=>r.left)),r=Math.max(...ps.map(r=>r.right));P.column=[Math.round(l),Math.round(r-l),Math.round(W-r)]}
for(const s of document.querySelectorAll('svg text'))if(getComputedStyle(s).fill==='rgb(0, 0, 0)')P.black++;
const o=document.createElement('script');o.type='application/json';o.id='__check_page';o.textContent=JSON.stringify(P).replace(/</g,'\\\\u003c');document.body.appendChild(o)})})();</script>""".replace("\n", "")


def browser():
    found = os.environ.get("CHROME") or shutil.which("chrome-headless-shell")
    if not found:
        hits = glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-*/chrome-headless-shell"))
        hits.sort(key=lambda p: int(re.search(r"chromium_headless_shell-(\d+)", p).group(1)))
        found = hits[-1] if hits else None
    if not found:
        sys.exit("no headless Chrome: set $CHROME, or install one (`npx playwright install chromium-headless-shell`)")
    return found


def probe(chrome, page, tmp, width, theme):
    src = page.read_text(encoding="utf-8")
    tag = PROBE.replace("<script>", f'<script data-theme="{theme}">', 1)
    base = f'<base href="{page.parent.resolve().as_uri()}/">'
    m = re.search(r"<head[^>]*>", src, re.IGNORECASE)
    src = src[:m.end()] + base + tag + src[m.end():] if m else base + tag + src
    copy = tmp / f"{width}-{theme}.html"
    copy.write_text(src, encoding="utf-8")
    cmd = [chrome, "--headless", "--no-sandbox", "--hide-scrollbars", "--disable-gpu", f"--window-size={width},1000",
           "--virtual-time-budget=10000", f"--blink-settings=preferredColorScheme={0 if theme == 'dark' else 1}",
           "--dump-dom", copy.as_uri()]
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=180).stdout
    m = re.search(r'<script type="application/json" id="__check_page">(.*?)</script>', out, re.DOTALL)
    if not m:
        return {"errors": ["the probe never reported (the page did not finish loading)"]}
    return json.loads(m.group(1))


def check(chrome, page):
    """problems as {(kind, what): [detail at the first width that shows it, [widths]]}, and the column note"""
    found, column = {}, None

    def add(kind, what, detail, at):
        found.setdefault((kind, what), [detail, []])[1].append(at)

    with tempfile.TemporaryDirectory() as tmp:
        for width, theme in [(w, "light") for w in WIDTHS] + [(DARK_WIDTH, "dark")]:
            r = probe(chrome, page, Path(tmp), width, theme)
            at = f"{width}px" + (" dark" if theme == "dark" else "")
            for e in r.get("errors", []):
                add("script or resource error", e, "", at)
            for what, detail in r.get("over", []):
                add("past the viewport", what, detail, at)
            if width >= TABLE_FROM:
                for what, detail in r.get("tables", []):
                    add("table", what, detail, at)
            if width == COLUMN_AT and r.get("column"):
                left, col, right = r["column"]
                column = f"prose column at {width}px: {col}px, gutters {left}px left and {right}px right"
            if theme == "dark" and r.get("black"):
                add("SVG text painted black", f"{r['black']} elements", "", at)
    problems = [f"{kind}: {what}" + (f": {detail}" if detail else "") + f" (at {', '.join(ats)})"
                for (kind, what), (detail, ats) in found.items()]
    return problems, column


def main(paths):
    if not paths:
        sys.exit(__doc__)
    chrome = browser()
    total = 0
    for p in map(Path, paths):
        problems, column = check(chrome, p)
        for line in ([column] if column else []) + problems:
            print(f"{p}: {line}")
        total += len(problems)
    print(f"FAIL: {total} problems" if total else "OK")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
