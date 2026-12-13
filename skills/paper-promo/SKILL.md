---
name: paper-promo
description: "Announce a paper on X / Twitter: a short thread (3–5 posts, every number traced to the paper, weighted length checked) with the paper's own explainer video or teaser figure attached to the first post. Use when the user says \"宣传论文\", \"写推特\", \"发推\", \"paper thread\", \"tweet this paper\", \"announce the paper\", or wants a social post or share image for their own paper."
argument-hint: "<arXiv-id | paper.pdf | latex-dir> [— posts: 4] [— link: <project page>]"
allowed-tools: Bash(*), Read, Write, Edit, Grep, Glob, WebFetch
---

# Paper Promo: X thread + paper media

Turns a finished paper into something a busy reader scrolls past in five seconds and still remembers: one problem, one idea, the headline numbers, and where to read more. The paper stays the source of truth; the thread and its media are derived from it and must never say more than it does.

Deliverables, all drafts handed to the user (this skill never posts anything):

1. `promo/thread.txt` — the thread, posts separated by a line `===`.
2. Media for the first post: the paper's own explainer video, or its teaser figure as a PNG.
3. `promo/group-post-zh.txt` — a Chinese announcement for WeChat / Feishu research groups (Section 3, `references/group-post-zh.md`), when the user asks for one or for a 群宣传 / 中文宣传.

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
| 1 | The hook: the paper's most surprising true claim as one concrete line, then its number, then the paper name + one-line idea, 🧵, arXiv link |
| 2 | Headline results as short bullets: benchmark count, baseline, range of gains, the single most striking number; transfer in one bullet |
| 3 | What the method lets the model do, in plain words — the property, not the mechanism — and the number for that alone |
| 4 | Links only: paper, project page (say what is on it: video, leaderboard), code status. Add "joint work with @…" only when the user gives handles; a list of plain names is dropped |

**Lead with the hook, not the problem.** A problem statement ("VLAs struggle with …") is what every paper in the field says, and readers scroll past it. Search the paper for the claim a reader would not expect, and open with it in plain words — typically a small, local or open model beating a large proprietary one, a cheap setup (one GPU, no API, no new data) matching an expensive one, or a gain far larger than the field's usual margin. Name the concrete thing (the model and its size, the GPU count, the rival system) rather than a category ("a small model"), and put the number on the next line. Order that line verdict, numbers, scope: "Our 7B open model beats a proprietary agent: 41.2% vs 35.0% on unseen tasks", not "On unseen tasks our 7B open model beats …" — the win lands first and the qualifier trails behind it. Pick the comparison where the paper's table supports it: if the paper wins on one benchmark and loses on another against the same rival, the hook names the benchmark it wins on.

Rules:

- **No method internals.** No block sizes, window counts, loss names, LoRA ranks, ablation tables. A reader who wants them clicks the paper. One plain sentence of *what it enables* replaces a paragraph of *how*.
- **No process words, no setup phrases.** "trained once", "fine-tuned on", "carries over" describe how the authors got there; write the outcome verb instead ("works on new tasks and robots"). Drop announcers like "The trick:", "Here's the thing:", "Key insight:" and start with the claim itself.
- **Bullets say the count, not the fraction.** "best open-source system on k benchmarks" reads stronger than "on k of N" when the bullet above already gives the total N.
- **When the user pastes back an edited draft**, their wording is the new baseline: keep it, restore the `===` post breaks, fix only typos and grammar, re-run the length check, and re-check any number or scope they changed against the paper.
- **Every number traces to the paper.** Same baseline, same benchmark, same unit as the cited table. Absolute deltas are "points", never "%". Do not round in the flattering direction.
- **No claims beyond the paper.** No "SOTA" unless the paper's table says so against the named field; no "open source" unless code is actually out.
- **Count what the paper counts.** "N benchmarks" is the paper's own count, not the number of table columns (one benchmark often has several splits). "Best" is scoped the way the table bolds it: if bold covers only open-source rows, write "best open-source system on k benchmarks", with k counted from the table and the total N given once (in the bullet above, or as "of N" where no bullet gives it), and never let it read as beating the closed-source rows.
- **When the user asks for a punchier claim than the paper supports**, write the strongest version the paper does support, and tell them which number or scope you could not use and why.
- **No fabricated social proof.** Never render fake likes, reposts or view counts, and never mock up a post as if already published.
- **No @handles you were not given.** Ask the user for collaborators' handles instead of guessing.
- **Length.** X counts weighted characters: every URL is 23, an emoji is 2, CJK characters are 2, the limit is 280 including the `n/N` suffix. Run `scripts/count_posts.py promo/thread.txt` and fix every post marked OVER; do not eyeball it.

## 3. Chinese group announcement

When the user asks for one, read `references/group-post-zh.md` and follow it.

## 4. Media for post 1: the paper's own video or figure

Use what the paper already has; do not generate a designed card.

1. **Explainer video first** (project page `static/videos/`, a talk teaser, a demo clip). Check it fits X's upload limits for a standard account — MP4 with H.264 video and AAC audio, ≤ 2 min 20 s, ≤ 512 MB:

   ```bash
   ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height -of compact <video.mp4>
   ```

   If it is too long, propose a cut point (`ffmpeg -ss <start> -t 140 -c copy`) instead of trimming silently.

   **The first frame must be the paper name over the teaser figure.** X and LinkedIn show the first frame as the thumbnail before anyone presses play, and a title card or a fade-in says nothing. A film made with paper-website already opens on it. Extract it (`ffmpeg -i <video.mp4> -frames:v 1 first.jpg`) and look at it. If it is not the teaser (a video made elsewhere), build `promo/first-frame.png` at the video's size: the paper's short name centred on top in bold, in the colour the video's own title uses (sample it from that frame), and the teaser (step 2 below) scaled to fill the rest on white. Prepend it as a 2-second still with silent audio, matching the video's frame rate and sample rate, which the command reads with ffprobe. Write a new file next to the drafts; never overwrite the project page's video:

   ```bash
   V=<video.mp4>
   FPS=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$V")
   SR=$(ffprobe -v error -select_streams a:0 -show_entries stream=sample_rate -of csv=p=0 "$V")
   ffmpeg -loop 1 -t 2 -framerate "$FPS" -i promo/first-frame.png -f lavfi -t 2 -i "anullsrc=r=$SR:cl=stereo" -i "$V" \
     -filter_complex "[0:v]setsar=1,format=yuv420p[t];[2:v]setsar=1,format=yuv420p[m];[t][1:a][m][2:a]concat=n=2:v=1:a=1[v][a]" \
     -map "[v]" -map "[a]" -c:v libx264 -crf 20 -r "$FPS" -c:a aac -movflags +faststart promo/video-teaser.mp4
   ```

   Then extract the new first frame and a frame just after 2 s, and look at both. The 2 s count toward the 2 min 20 s limit.
2. **Otherwise the teaser figure** (usually Figure 1). Export it from the paper's figure source or the PDF page at ≥ 1600 px wide, PNG, cropped to the figure without the caption.

## 5. Hand over

Show each post in its own code block for copy-paste, the weighted length of each, the video (with its duration and size) or the figure PNG, and a short list of choices the user may want to change (dropped numbers, missing handles, code-release wording). Posting is the user's step.
