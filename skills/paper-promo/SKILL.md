---
name: paper-promo
description: "Announce a paper on X / Twitter: a short thread (3–5 posts, every number traced to the paper, weighted length checked) with the paper's own explainer video or teaser figure attached to the first post. Use when the user says \"宣传论文\", \"写推特\", \"发推\", \"paper thread\", \"tweet this paper\", \"announce the paper\", or wants a social post or share image for their own paper."
argument-hint: "<arXiv-id | paper.pdf | latex-dir> [— posts: 4] [— link: <project page>]"
allowed-tools: Bash(*), Read, Write, Edit, Grep, Glob, WebFetch
---

# Paper Promo: X thread + paper media

Turns a finished paper into something a busy reader scrolls past in five seconds and still remembers: one problem, one idea, the headline numbers, and where to read more. The paper stays the source of truth; the thread and its media are derived from it and must never say more than it does.

Deliverables, both drafts handed to the user (this skill never posts anything):

1. `promo/thread.txt` — the thread, posts separated by a line `===`.
2. Media for the first post: the paper's own explainer video, or its teaser figure as a PNG.

## 1. Read the paper first

Collect, with a pointer to where each fact lives (abstract sentence, table, figure):

- the problem in one sentence, phrased as a pain a reader already feels;
- the idea in one sentence, ideally a contrast ("retrieve, don't compress");
- 2–4 headline numbers, each with its baseline and benchmark;
- what is public: arXiv link, project page, code (released or "upon acceptance"), weights.

If a number appears with two readings (e.g. the abstract says "%" but the table delta is absolute points), use the table's reading and say "points".

## 2. Write the thread

Default 4 posts. Shape:

| Post | Content |
|---|---|
| 1 | The problem as a concrete pain, then the paper name + one-line idea, 🧵, arXiv link |
| 2 | What the method lets the model do, in plain words — the property, not the mechanism |
| 3 | Headline results: backbone, baseline, range of gains, the single most striking number; transfer / extra settings in one line |
| 4 | Links: paper, project page, code status; "joint work with …" |

Rules:

- **No method internals.** No block sizes, window counts, loss names, LoRA ranks, ablation tables. A reader who wants them clicks the paper. One plain sentence of *what it enables* replaces a paragraph of *how*.
- **Every number traces to the paper.** Same baseline, same benchmark, same unit as the cited table. Absolute deltas are "points", never "%". Do not round in the flattering direction.
- **No claims beyond the paper.** No "SOTA" unless the paper's table says so against the named field; no "open source" unless code is actually out.
- **No fabricated social proof.** Never render fake likes, reposts or view counts, and never mock up a post as if already published.
- **No @handles you were not given.** Ask the user for collaborators' handles instead of guessing.
- **Length.** X counts weighted characters: every URL is 23, an emoji is 2, CJK characters are 2, the limit is 280 including the `n/N` suffix. Run `scripts/count_posts.py promo/thread.txt` and fix every post marked OVER; do not eyeball it.

## 3. Media for post 1: the paper's own video or figure

Use what the paper already has; do not generate a designed card.

1. **Explainer video first** (project page `static/videos/`, a talk teaser, a demo clip). Check it fits X's upload limits for a standard account — MP4 with H.264 video and AAC audio, ≤ 2 min 20 s, ≤ 512 MB:

   ```bash
   ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height -of compact <video.mp4>
   ```

   If it is too long, propose a cut point (`ffmpeg -ss <start> -t 140 -c copy`) instead of trimming silently.
2. **Otherwise the teaser figure** (usually Figure 1). Export it from the paper's figure source or the PDF page at ≥ 1600 px wide, PNG, cropped to the figure without the caption.

## 4. Hand over

Show each post in its own code block for copy-paste, the weighted length of each, the video (with its duration and size) or the figure PNG, and a short list of choices the user may want to change (dropped numbers, missing handles, code-release wording). Posting is the user's step.
