---
name: paper-website
description: "Build a paper's project page (one HTML file plus its figures and videos), its leaderboard page, and a narrated promo film made with HyperFrames, both from the paper's own sources: figures redrawn as SVG by the paper's plotting code, tables converted from the .tex, short captions, numbers from the paper's data file, a light narrated film with captions. Use when the user says 做网页, 项目主页, project page, paper website, 宣传视频, promo video, explainer video, 讲解视频, 用 hyperframes 做视频, 网页太丑, 不要自创图, 要强调赢, leaderboard page, or asks to restyle a paper page after the authors' other sites. Not for posters (paper-poster-html) or slides (paper-slides)."
argument-hint: "[paper-source-dir] [— look-like: <url of the authors' other project page>]"
allowed-tools: Bash(*), Read, Write, Edit, Grep, Glob, WebFetch
---

# Paper website: the paper's own figures on a page, and a narrated film

Working on: **$ARGUMENTS**

Two deliverables, one source of truth. The **page** shows the paper itself: its Figure 1, its main table,
its key figure, its abstract, with their captions. The **film** (about 90–100 s, 1920×1080) retells the
paper with a voice, captions and animation. Every number on either comes from the paper's data file;
every image is a repo original.

## Rulings that hold for every paper

1. **Never invent a figure or chart for the page.** No hand-drawn bar charts, no redrawn method
   diagrams, no figure that is not in the paper. Use the paper's own figures and tables.
   A diagram that exists in the repo but is not `\input` by the paper is not "Figure 1".
2. **Work from sources, never from the compiled PDF.** Redraw each figure with the paper's own
   plotting code, writing SVG instead of PDF, so it stays sharp at any width. Prove it is the same
   figure: run the same code to PDF and compare its bytes with the submitted or compiled PDF. A figure
   with no code uses the repo's original image files. Rasterizing the PDF gives blurry figures and is out.
3. **Tables are converted, not retyped.** `scripts/tex_to_html.py` turns the .tex into
   HTML and stops on anything it cannot convert, so no cell is silently altered. Keep every row group,
   every mark (†, bold, underline), the highlighted rows and the "–" cells. Number figures and tables
   as the paper does: count the floats in `\input` order.
4. **Prose numbers come from the paper's data file** (the one its tables are generated from), never
   from memory. Result sentences have the method as their subject.
5. **The film may animate a chart; the page may not redraw one.** A chart in the film is a moving
   retelling and can be drawn for the screen, but its numbers come from the same data file and its
   images from the same originals.
6. **Look like the authors' other pages.** Ask for, or find, the authors' existing project pages and
   explainer videos; screenshot them before designing. Without them, use `templates/project-page.html`
   (minimalist academic) and `templates/video/` (light explainer). Rejected looks: a left-aligned
   title with big sans display type, figures stranded at one side of the column, a dark film, a silent film,
   **black 1px frames on every box and a stark pure-white ground** (reads as an unstyled document).
   The template's look: warm off-white ground (`#f7f6f3`), white cards with grey hairlines (`#e3e0da`),
   10–14 px radii and a soft shadow; the paper's accent as a 3 px rule on the title block, abstract and
   method cards, plus the primary pill button and our table rows. When restyling, change only colour,
   ground and borders unless the user asks for more; keep the fonts and layout.
7. **Few words on the page.** The page is skimmed, not studied; the paper holds the full text.
   - Figure and table captions: one or two short sentences, the finding plus what a reader needs to read
     the figure (what the marks, colours or columns mean). They need not match the paper's caption word
     for word; their numbers still come from the data file (rule 4).
   - Section intros and method cards: at most two sentences each. The abstract stays verbatim.
   - Never hide text behind `<details>`, "Details", "Read more" or other toggles: cut it instead.
8. **Nothing internal leaks.** No machine names, local paths, run, checkpoint or dataset directory
   names, no hardware the authors keep private. Grep the page before every publish.
9. **Lead with the win.** The page is there to show the method winning, so what a skimmer reads first
   states a win:
   - The title block's sentence, every stat tile and every section heading say what the method beats,
     where, and by how much ("ranks first overall, 14.0 points ahead of the next system"). Name the
     strongest rival it beats, above all one built on the same base model.
   - The title block states the method's own standing (its rank), not a multiple over one weak rival:
     "more than doubles X" reads as unfair when the method adds only a few points over its own base.
   - The first sentence of each section intro is that win, with the method as its subject.
   - Protocol, episode counts, who ran which row and how the rows were chosen go into the table caption
     or a footnote. Never open the page or a section with them, nor with what a benchmark lacks
     ("X has no official leaderboard").
   - A ranking page gives every board the method tops a "1st" tile and a Rank column.
   - A benchmark whose official leaderboard has many entries above the method stays off the ranking
     page, even where the method tops the paper's own rows: first among picked rows reads as hiding
     the rest.
   - A column that pools the others (Overall, Average) goes last, right of the columns it pools.
   - A row the method beats is ranked with the rest, even where the paper lists its group apart
     (for example, agents on a closed model): a separate list hides a win.
   - Every system the method beats goes on the ranked board: the benchmark paper's rows (its ablations
     that swap a component included), the official leaderboard's entries, results posted in an issue on
     the benchmark's repository. Leave out another paper's ablation variants when that paper's own main
     row is not on the page: alone they read as picking its weak runs.
   - Rows the method loses to keep the paper's placement (for example, listed apart) under a neutral
     caption; the title block, headings and intros do not bring them up.
   - Of the closed-model systems above the method that the paper does not list (an official
     leaderboard's entries), add only one or two scoring closest to it, listed apart and unranked, so a
     reader sees an open, local method level with closed ones; never every closed entry above it.
   - The win is bounded by the data: a rank holds only among the rows ranked with it, and no word is
     stronger than the numbers.
   - A speed or cost comparison is end to end, whole system against whole system. A column that times
     or counts only the part the method is light on (one model's calls, its tokens) is unfair and stays
     off the page; if the method loses end to end, compare success only.

## Step 1: collect the sources

- The paper's .tex source (a clone of the writing repo or the Overleaf project), `main.tex` for float order.
- The plotting code and the data file it reads; the original frames behind any composite figure
  (often with a spec file holding the text printed on each frame).
- The authors' other project pages and videos (rule 6), the supplementary videos.

## Step 2: figures as SVG

Call the paper's own figure functions with an `.svg` path. With matplotlib:

- `savefig(..., metadata=...)`: the SVG backend rejects the PDF key `CreationDate`; pass `{"Date": None}`.
- Keep `svg.fonttype = "path"` (the default): text becomes outlines, so the page shows the paper's fonts.
- If the figure code measures the text width with LaTeX, give it a full TeX Live on `PATH`; a minimal
  TeX install missing a package makes the measurement fail.
- Before publishing, strip the `<!DOCTYPE svg ...>` line if the host refuses XML with DTDs. The drawing
  does not change.

Write both PDF and SVG in one script and print whether each PDF equals the submitted one. Only then use the SVGs.

## Step 3: tables

```bash
python3 scripts/tex_to_html.py table   <tex>/tables/main.tex     --macro 'method=NAME' > table.html
```

`--macro` expands the paper's name macros. The table prints as `<table class="ptab">`, styled by the
template; highlighted rows (`\rowcolor`) get `class="ours"`. Paste the output unchanged.

## Step 4: the page

Start from `templates/project-page.html`. Its order:
- a sticky bar with the name in the centre;
- a framed, centred title block with authors, affiliations and buttons;
- Figure 1 straight under the title;
- the film, then the abstract (verbatim);
- the method as cards;
- the main table with its caption above it, and optionally one card per benchmark with an original task frame;
- the second finding as figure-beside-text, then BibTeX with a copy button, then a footer.

Buttons link to real resources or to sections of the page, never to placeholders.

**Look before publishing.** HyperFrames installs a headless Chrome (`chrome-headless-shell`); serve the
folder and screenshot it at laptop and phone width:

```bash
(cd site && timeout 120 python3 -m http.server 8765 --bind 127.0.0.1 &)
for w in 1280 390; do chrome-headless-shell --no-sandbox --hide-scrollbars --window-size=$w,9000 \
  --virtual-time-budget=8000 --screenshot=page_$w.png http://127.0.0.1:8765/index.html; done
ffmpeg -v error -i page_1280.png -vf crop=1280:2400:0:0 top.png   # read it in parts
```

Check:
- the column is centred;
- the table scrolls inside its frame at 390 px and the page never scrolls sideways;
- every SVG and frame loads;
- the figure and table numbers match the paper;
- justified text has no rivers on the phone (the template left-aligns it there);
- no box has a black frame, and no caption runs past the lines rule 7 allows.

## Step 5: the film

Make a HyperFrames project (`npx hyperframes init`, or copy `templates/video/`). Load HyperFrames' own
authoring skills (`skills/hyperframes`, `skills/hyperframes-cli` in its repo) for the composition rules.

**Look** (the light explainer):
- a pale ground `#f2f3f8` with a faint 64 px grid and one soft glow in the paper's accent;
- white cards with a 2 px border;
- a small uppercase monospace kicker over a bold title, with one accent phrase;
- a dark rounded caption pill that follows the narration line by line;
- text accents darkened until they pass 4.5:1 on the ground.

**The voice is the clock.**
- `narration.json` lists the scenes and their lines. `text` is the caption, `say` is what the voice reads.
- Copy `scripts/narrate.py` into the project and run `HYPERFRAMES_CLI="npx hyperframes" python3 narrate.py`.
  It voices each line with HyperFrames' local Kokoro TTS (voice `am_michael`; narration only, no music) and writes:
  - `assets/narration.wav`;
  - the scene hosts and captions in `index.html`;
  - each scene's `const L = [[start, end], ...], D = length; // narration.json`.
- Key every animation off `L` and `D`. When a line changes, rerun narrate.py: never retime by hand.

**Write `say` for the voice:**
- Acronyms read as letters are written in plain capitals (`VLA`, `GPT`). A hyphenated `V-L-A` swallows
  its last letter mid-sentence, and `G.P.T.` drags.
- A capitalised name meant as a word is written in title case (`Name`, not `NAME`).
- Numbers and model versions are spelled out ("twelve point five", "version three point eight").
- Before voicing, look at the phonemes and stress:
  `python3 -c "from kokoro_onnx.tokenizer import Tokenizer; print(Tokenizer().phonemize('...', 'en-us'))"`.

**Check, then render:**
- `npx hyperframes lint` and `npx hyperframes check --json`: fix contrast, overflow and unread lines.
  Lengthen a scene's `tail` when its last caption is cut short. Mark decorative overflow with `data-layout-allow-overflow`.
  Frame 0 is the thumbnail on social players, so the title is on screen at 0 s rather than fading in.
  Nothing holds still for more than 3 s: add a slow drift, or put `data-hold` where stillness is meant.
- `npx hyperframes snapshot --at 3,12,30,... --no-end -o snaps`: look at one frame per beat.
- `npx hyperframes transcribe line.wav --model small.en` on each line's wav, not the whole track.
  Word times drift on long tracks. The command writes `transcript.json` next to the audio, so move it out of the repo.
- Render with FFmpeg 5.1 or newer first on `PATH` (HyperFrames passes `-fps_mode`):
  `npx hyperframes render --quality delivery --workers 8 -o film.mp4`. Bound the CPU (`taskset`, `OMP_NUM_THREADS`);
  local TTS and the render both take every core by default.
- Loudness about −21 LUFS integrated: `ffmpeg -nostats -i film.mp4 -vn -af ebur128 -f null -`.
- Web copy and poster:
  - `ffmpeg -i film.mp4 -c:v libx264 -preset slow -crf 22 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart web.mp4`
  - `ffmpeg -ss 2 -i film.mp4 -frames:v 1 -vf scale=1280:-1 -q:v 3 poster.jpg`

Keep renders, TTS caches and wavs out of git (the template's `.gitignore`); commit the sources
(`index.html`, `compositions/`, `narration.json`, `narrate.py`).

## Step 6: publish

Publish the page with its `fig/` and `media/` files. Republish later versions to the same URL and record
the URL where the project keeps its page links. When an asset is renamed or dropped, remove the old
published file too. Before each publish:
- the page is committed;
- the privacy grep is clean;
- the SVGs are the ones whose PDFs matched.
