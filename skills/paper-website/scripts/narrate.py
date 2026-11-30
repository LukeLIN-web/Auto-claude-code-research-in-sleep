"""Voice narration.json and lay the film out on it.

Each line is spoken with HyperFrames' local Kokoro TTS; the voice is the clock.
Writes assets/narration.wav, the scene hosts, audio clip and captions in index.html,
and each scene's line times and length (`const L = ..., D = ...; // narration.json`) in its composition.

    HYPERFRAMES_CLI="npx hyperframes" python3 narrate.py
"""

import hashlib
import json
import os
import re
import shlex
import subprocess
import tempfile
import wave
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLI = shlex.split(os.environ.get("HYPERFRAMES_CLI", "npx hyperframes"))
CACHE = HERE / "assets" / "tts"
BEGIN, END = "<!-- narration:begin -->", "<!-- narration:end -->"


def speak(text, voice):
    out = CACHE / f"{hashlib.sha1(f'{voice}|{text}'.encode()).hexdigest()[:16]}.wav"
    if not out.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile("w", suffix=".txt") as f:
            f.write(text)
            f.flush()
            subprocess.run([*CLI, "tts", "--text-file", f.name, "-v", voice, "-o", str(out)], check=True, cwd=HERE)
    with wave.open(str(out)) as w:
        return w.getparams(), w.readframes(w.getnframes())


def layout(spec):
    t, scenes = 0.0, []
    for sc in spec["scenes"]:
        local, lines = sc["lead"], []
        for ln in sc["lines"]:
            params, frames = speak(ln["say"], spec["voice"])
            dur = len(frames) / (params.sampwidth * params.framerate)
            lines.append({**ln, "start": local, "end": local + dur, "params": params, "frames": frames})
            local += dur + spec["gap"]
        length = max(sc.get("min", 0.0), lines[-1]["end"] + sc["tail"])
        scenes.append({"id": sc["id"], "start": t, "duration": length, "lines": lines})
        t += length
    return scenes, t


def write_audio(scenes, total):
    params = scenes[0]["lines"][0]["params"]
    step = params.sampwidth * params.nchannels
    pcm = bytearray(int(total * params.framerate) * step)
    for sc in scenes:
        for ln in sc["lines"]:
            at = int((sc["start"] + ln["start"]) * params.framerate) * step
            pcm[at:at + len(ln["frames"])] = ln["frames"]
    with wave.open(str(HERE / "assets" / "narration.wav"), "wb") as w:
        w.setparams(params)
        w.writeframes(bytes(pcm))


def captions(scenes):
    cues = []
    for sc in scenes:
        for i, ln in enumerate(sc["lines"]):
            nxt = sc["lines"][i + 1]["start"] if i + 1 < len(sc["lines"]) else ln["end"] + 0.4
            cues.append((sc["start"] + ln["start"], sc["start"] + min(nxt, sc["duration"] - 0.05), ln["text"]))
    return cues


def write_index(scenes, total):
    html = (HERE / "index.html").read_text()
    hosts = "\n".join(
        f'      <div id="{sc["id"]}" data-composition-id="{sc["id"]}" data-composition-src="compositions/{sc["id"]}.html"\n'
        f'           data-start="{sc["start"]:.2f}" data-duration="{sc["duration"]:.2f}" data-track-index="1"'
        f' data-track-kind="graphics" data-width="1920" data-height="1080"></div>'
        for sc in scenes)
    cues = captions(scenes)
    pills = "\n".join(f'        <div class="cap" id="cap-{i}"><span>{escape(c[2])}</span></div>' for i, c in enumerate(cues))
    tweens = "\n".join(
        f'        tl.fromTo("#cap-{i}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.12 }}, {a:.2f});\n'
        f'        tl.to("#cap-{i}", {{ opacity: 0, duration: 0.12 }}, {b - 0.12:.2f});'
        for i, (a, b, _) in enumerate(cues))
    block = f"""{BEGIN}
{hosts}
      <audio id="narration" class="clip" data-start="0" data-duration="{total:.2f}" data-track-index="2"
             data-volume="1" src="assets/narration.wav"></audio>
      <div id="captions" data-layout-ignore>
{pills}
      </div>
      <script>
        const tl = gsap.timeline({{ paused: true }});
{tweens}
        window.__timelines["main"] = tl;
      </script>
      {END}"""
    html = re.sub(re.escape(BEGIN) + ".*?" + re.escape(END), lambda _: block, html, flags=re.S)
    html = re.sub(r'(<div id="root"[^>]*data-duration=")[0-9.]+', rf"\g<1>{total:.2f}", html)
    (HERE / "index.html").write_text(html)


def write_scene_times(scenes):
    for sc in scenes:
        path = HERE / "compositions" / f'{sc["id"]}.html'
        times = ", ".join(f'[{ln["start"]:.2f}, {ln["end"]:.2f}]' for ln in sc["lines"])
        line = f'const L = [{times}], D = {sc["duration"]:.2f}; // narration.json'
        src, n = re.subn(r"const L = .*; // narration\.json", line, path.read_text())
        assert n == 1, f"{path.name}: needs one `const L = ..., D = ...; // narration.json` line"
        path.write_text(src)


def main():
    spec = json.loads((HERE / "narration.json").read_text())
    scenes, total = layout(spec)
    write_audio(scenes, total)
    write_index(scenes, total)
    write_scene_times(scenes)
    for sc in scenes:
        print(f'{sc["id"]:<10} {sc["start"]:6.2f} +{sc["duration"]:5.2f}  ' +
              "  ".join(f'{ln["start"]:.2f}-{ln["end"]:.2f}' for ln in sc["lines"]))
    print(f"total {total:.2f} s")


if __name__ == "__main__":
    main()
