# Launch thread (tweet, first announcement of a paper)

Turns a finished paper into something a busy reader scrolls past in five seconds and still remembers: one problem, one idea, the headline numbers, and where to read more. The rules in `SKILL.md` apply to every post here too.

## 1. Read the paper first

Collect, with a pointer to where each fact lives (abstract sentence, table, figure):

- the problem in one sentence, phrased as a pain a reader already feels;
- the idea in one sentence, ideally a contrast ("retrieve, don't compress");
- 2–4 headline numbers, each with its baseline and benchmark;
- what is public: arXiv link, project page, code (released or "upon acceptance"), weights.

## 2. Write the thread

Default 4 posts, in `promo/thread.txt`, separated by a line `===`. Shape:

| Post | Content |
|---|---|
| 1 | The hook: the paper's most surprising true claim as one concrete line, then its number, then the paper name + one-line idea, 🧵, arXiv link |
| 2 | Headline results as short bullets: benchmark count, baseline, range of gains, the single most striking number; transfer in one bullet |
| 3 | What the method lets the model do, in plain words — the property, not the mechanism — and the number for that alone |
| 4 | Links only: paper, project page (say what is on it: video, leaderboard), code status. Add "joint work with @…" only when the user gives handles; a list of plain names is dropped |

**Lead with the hook, not the problem.** A problem statement ("VLAs struggle with …") is what every paper in the field says, and readers scroll past it. Search the paper for the claim a reader would not expect, and open with it in plain words — typically a small, local or open model beating a large proprietary one, a cheap setup (one GPU, no API, no new data) matching an expensive one, or a gain far larger than the field's usual margin. Name the concrete thing (the model and its size, the GPU count, the rival system) rather than a category ("a small model"), and put the number on the next line. Order that line verdict, numbers, scope: "Our 7B open model beats a proprietary agent: 41.2% vs 35.0% on unseen tasks", not "On unseen tasks our 7B open model beats …" — the win lands first and the qualifier trails behind it. Pick the comparison where the paper's table supports it: if the paper wins on one benchmark and loses on another against the same rival, the hook names the benchmark it wins on.

- **No process words, no setup phrases.** "trained once", "fine-tuned on", "carries over" describe how the authors got there; write the outcome verb instead ("works on new tasks and robots"). Drop announcers like "The trick:", "Here's the thing:", "Key insight:" and start with the claim itself.
- **Bullets say the count, not the fraction.** "best open-source system on k benchmarks" reads stronger than "on k of N" when the bullet above already gives the total N.
- **Count what the paper counts.** "N benchmarks" is the paper's own count, not the number of table columns (one benchmark often has several splits). "Best" is scoped the way the table bolds it: if bold covers only open-source rows, write "best open-source system on k benchmarks", with k counted from the table and the total N given once (in the bullet above, or as "of N" where no bullet gives it), and never let it read as beating the closed-source rows.

## 3. Media for post 1: the paper's own video or figure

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
