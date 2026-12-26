# The annotatable HTML page (Step 9, `— lang: zh`)

- **Sources in `OUT_DIR/.src/`.** `review_X.md` (English) and its
  **line-aligned** translation `review_X.zh.md` (same line count; blank lines
  and list markers on the same lines); `NOTES_X.zh.md` holds the findings
  (`##` tiers, `###` per item, `-` bullets). Every later edit to
  `review_X.md` is applied to its zh twin line-for-line, then the page is
  rebuilt.
- **Build with the bundled script, never by hand** (template
  `annot_template.html`; single local file, inline CSS/JS):
  `python3 <skill>/md_to_annot_html.py .src/review_X.zh.md review_X.zh.html --en .src/review_X.md --notes .src/NOTES_X.zh.md`.
  Findings lines carry no English and are reported as "NOTES 第 n 行" in
  批改清单 and `read_annot.py`. Each paragraph is editable with highlight /
  strikethrough / insert / note, autosave to localStorage, and two exits:
  **批改清单** (per edited paragraph: English, original zh, edited zh, note)
  and **保存到文件** (writes the state back into the page). No whole-text
  export (user, 2026-10-13).
- **Side column.** A zh line may end with ` ⟦<label>⟧ <quote>` parts, one per
  quote; the label is a short word such as 证据, 原问题 or 作者回复. The text
  before the first marker is the editable paragraph, and each quote is shown
  read-only under its label in a right-hand column (stacked below on narrow
  screens) and copied into 批改清单. The en twin line carries no markers. Use
  it wherever the user must check a judgment against the source: the rebuttal
  assessment (Step 10) always, and NOTES items on request.
- **Rebuilding.** First read the page's embedded annotations
  (`read_annot.py`) and back the page up to `.backup/<date>/` — the rebuild
  overwrites the state saved in it. Use `--legacy <old.html>` to keep pending
  annotations (mapped by line text; the script prints the ones lost — tell the
  user), or `--applied` after their annotations have been applied (new
  localStorage key, page opens clean).
- **Reading the user's annotations** (我批注了 / 更新一下). Claude cannot read
  localStorage; 保存到文件 writes into the page's own file (Chrome / Edge: the
  first click asks for the page file — the dialog starts on the Desktop, so
  the page shows its folder path; later clicks overwrite in place; Safari /
  Firefox download `*.批改快照.html`). Run `python3 <skill>/read_annot.py
  <page.html>` on the page in OUT_DIR; if empty, look in `~/Downloads` for the
  newest `*.批改快照.html`, `*.批改清单.md` or a full-page Save As copy. Only if
  none exists, ask for 保存到文件 — never ask the user to edit a `.md`.
- **Serve and open — no browser automation.** After every rebuild, serve
  OUT_DIR on a fixed port for this session only:
  `python3 -m http.server 8765 --bind 127.0.0.1`, run in the background and
  tied to the session (no nohup, no launchd: macOS blocks a launchd job from
  reading ~/Desktop). `curl` the page for a 200 and open it for the user at
  `http://127.0.0.1:8765/<page>.html`. Never drive or debug the page with
  Playwright or another browser tool (user 2026-11-18「以后不要开playwright调试
  html」); check the build from the script output (block count, lost
  annotations) and `read_annot.py` (an untouched page reports no state).
  Never change the port: saved annotations are stored per origin, so a new
  port hides them.
