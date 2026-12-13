# The film (paper-website, step 5)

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
  Frame 0 is the thumbnail on social players: the paper's short name in bold over the teaser figure on white,
  on screen at 0 s rather than fading in (the template's `compositions/title.html`, with the figure at
  `assets/teaser.png`), so paper-promo posts the film as it is (user 2026-12-12 chose this over a title card).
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
