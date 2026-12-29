#!/usr/bin/env python3
"""Close one returned reviewer thread: its reply, what it ran under, what it opened, its trace.

Run from the project root, once per thread, when the thread returns:

    python3 save_thread.py --thread logic --thread-id <id> \\
        --prompt-file <logic_prompt.txt> --out <report dir> [--review-dir <dir>]

It reads the thread's Codex session rollout (found by thread id under
$CODEX_HOME/sessions, default ~/.codex/sessions; or --rollout <file> when the
reviewer ran on another machine and the rollout was copied over), then

- writes the reviewer's final reply to <out>/<thread>_review.md
  (<thread>_review_round<N>.md from round 2 on);
- prints the model, effort, sandbox and cwd the thread ran under, and how many
  commands and web searches it made;
- with --review-dir (the reviewer had a directory of its own), prints every path
  the thread opened outside that directory, other than the prompt file and the
  files the prompt names, and exits 1 after saving when there is one;
- saves the trace through tools/save_trace.sh under
  .aris/traces/research-review/, adds the input mode, cwd, command count and
  outside paths to the call's meta.json, and copies the rollout beside it.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

SYSTEM_PREFIXES = ("/usr/", "/bin/", "/sbin/", "/lib/", "/lib64/", "/dev/", "/proc/", "/sys/", "/etc/")
PATH_TOKEN = re.compile(r"(?<![\w.:$}/-])(?:~|\.\.)?/[\w.@%+~-]+(?:/[\w.@%+~-]+)*")


def find_rollout(thread_id: str) -> Path:
    home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    hits = sorted((home / "sessions").rglob(f"rollout-*{thread_id}.jsonl"))
    if not hits:
        sys.exit(f"save_thread: no rollout for thread {thread_id} under {home / 'sessions'}; "
                 "if the reviewer ran on another machine, copy its rollout here and pass --rollout")
    return hits[-1]


def read_rollout(path: Path) -> dict:
    """Facts of one session rollout: how it ran, its commands, its final reply."""
    run = {"thread_id": None, "model": None, "effort": None, "sandbox": None, "cwd": None,
           "commands": [], "web_searches": 0, "reply": None, "finished": False}
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        payload = event.get("payload") or {}
        kind = event.get("type")
        if kind == "session_meta":
            run["thread_id"] = payload.get("id")
            run["cwd"] = payload.get("cwd")
        elif kind == "turn_context":
            run["model"] = payload.get("model")
            run["effort"] = payload.get("effort")
            run["sandbox"] = (payload.get("sandbox_policy") or {}).get("type")
            run["cwd"] = payload.get("cwd") or run["cwd"]
        elif kind == "event_msg" and payload.get("type") == "item_completed":
            item = payload.get("item") or {}
            if item.get("type") == "CommandExecution":
                command = item.get("command") or []
                cwd = urlparse(item.get("cwd") or "")
                run["commands"].append({
                    "cmd": command[-1] if isinstance(command, list) and command else str(command),
                    "cwd": unquote(cwd.path) if cwd.scheme == "file" else item.get("cwd") or "",
                })
            elif item.get("type") == "Extension" and item.get("kind") == "web.search":
                run["web_searches"] += 1
        elif kind == "event_msg" and payload.get("type") == "task_complete":
            run["reply"] = payload.get("last_agent_message")
            run["finished"] = True
    if run["thread_id"] is None:
        sys.exit(f"save_thread: {path} has no session_meta line; pass the session rollout "
                 "(rollout-*.jsonl), not the `codex exec --json` events file")
    return run


def outside_paths(run: dict, review_dir: Path, prompt_file: Path) -> list[str]:
    """Paths the thread's commands name, or ran in, that are neither under review_dir nor given by the prompt."""
    root = review_dir.resolve()
    named = PATH_TOKEN.findall(prompt_file.read_text(encoding="utf-8"))
    # the prompts' own directory may be listed; a file in it still has to be named by the prompt
    given = {prompt_file.resolve(), prompt_file.resolve().parent,
             *(Path(os.path.expanduser(token.rstrip("."))).resolve() for token in named)}

    def inside(path: Path) -> bool:
        return path == root or root in path.parents

    found: list[str] = []
    for command in run["commands"]:
        cwd = Path(command["cwd"] or root)
        if not inside(cwd.resolve()):
            found.append(f"{cwd}  (cwd of: {command['cmd'][:120]})")
        for token in PATH_TOKEN.findall(command["cmd"]):
            path = Path(os.path.expanduser(token))
            path = (path if path.is_absolute() else cwd / path).resolve()
            if inside(path) or path in given or str(path) == "/" or str(path).startswith(SYSTEM_PREFIXES):
                continue
            if path.exists():
                found.append(f"{path}  (in: {command['cmd'][:120]})")
    return list(dict.fromkeys(found))


def trace_helper() -> Path:
    """tools/save_trace.sh by the chain of shared-references/integration-contract.md §2."""
    candidates = [Path(".aris/tools/save_trace.sh"), Path("tools/save_trace.sh")]
    if os.environ.get("ARIS_REPO"):
        candidates.append(Path(os.environ["ARIS_REPO"]) / "tools" / "save_trace.sh")
    candidates.append(Path(__file__).resolve().parents[3] / "tools" / "save_trace.sh")
    pointer = Path.home() / ".aris" / "repo"
    if pointer.is_file():
        candidates.append(Path(pointer.read_text(encoding="utf-8").strip()) / "tools" / "save_trace.sh")
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    sys.exit("save_thread: tools/save_trace.sh not found; set ARIS_REPO to the skill repository")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--thread", required=True, choices=["logic", "structure"])
    ap.add_argument("--thread-id", help="the reviewer thread id; finds the rollout")
    ap.add_argument("--rollout", type=Path, help="the session rollout file, when it is not under $CODEX_HOME")
    ap.add_argument("--prompt-file", required=True, type=Path, help="the prompt file the thread was sent")
    ap.add_argument("--out", required=True, type=Path, help="report directory; the reply is written here")
    ap.add_argument("--review-dir", type=Path, help="the directory the reviewer was given; runs the scope check")
    ap.add_argument("--round", type=int, default=1)
    ap.add_argument("--tool", default="mcp__codex__codex", help='how it was called; "codex exec" on that route')
    ap.add_argument("--verdict", default="", help="the score and verdict as the reviewer gave them")
    ap.add_argument("--executor-model", default="", help="the model running this skill, if known")
    ap.add_argument("--scope-incomplete", action="store_true",
                    help="the reviewer did not cover the files it was given")
    args = ap.parse_args()
    if not (args.thread_id or args.rollout):
        ap.error("give --thread-id or --rollout")

    rollout = args.rollout or find_rollout(args.thread_id)
    run = read_rollout(rollout)
    if not run["finished"] or not run["reply"]:
        sys.exit(f"save_thread: thread {run['thread_id']} has no completed turn in {rollout}; it is still running or failed")

    suffix = "" if args.round == 1 else f"_round{args.round}"
    args.out.mkdir(parents=True, exist_ok=True)
    reply = args.out / f"{args.thread}_review{suffix}.md"
    reply.write_text(run["reply"], encoding="utf-8")

    outside = outside_paths(run, args.review_dir, args.prompt_file) if args.review_dir else None  # None: not checked
    print(f"thread {run['thread_id']}: model {run['model']}, effort {run['effort']}, "
          f"sandbox {run['sandbox']}, cwd {run['cwd']}")
    print(f"{len(run['commands'])} commands, {run['web_searches']} web searches; reply -> {reply}")
    if outside is not None:
        print(f"outside {args.review_dir}: {len(outside)} path(s)")
        for path in outside:
            print(f"  {path}")

    purpose = f"round-{args.round}-{args.thread}"
    command = ["bash", str(trace_helper()), "--skill", "research-review", "--purpose", purpose,
               "--backend", "codex", "--tool", args.tool, "--thread-id", run["thread_id"],
               "--model", run["model"] or "", "--reported-reviewer-model", run["model"] or "",
               "--effort", run["effort"] or "", "--prompt-file", str(args.prompt_file),
               "--response-file", str(reply), "--verdict", args.verdict, "--review-completed"]
    if args.executor_model:
        command += ["--executor-model", args.executor_model]
    if not outside and not args.scope_incomplete:
        command.append("--review-scope-complete")
    saved = subprocess.run(command, capture_output=True, text=True)
    match = re.search(r"Trace saved: (\S+)", saved.stdout + saved.stderr)
    if saved.returncode != 0 or not match:
        sys.exit(f"save_thread: save_trace.sh failed (exit {saved.returncode}): {saved.stderr.strip()}")

    prefix = Path(match.group(1))
    meta_path = prefix.parent / (prefix.name + ".meta.json")
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    given_types = {path.suffix for path in args.review_dir.rglob("*")} if args.review_dir else set()
    meta.update({
        "tool": args.tool,
        "review_input": "pdf" if ".pdf" in given_types and ".tex" not in given_types else "source",
        "cwd": run["cwd"],
        "sandbox": run["sandbox"],
        "commands": len(run["commands"]),
        "web_searches": run["web_searches"],
        "outside_paths": outside,
        "rollout": prefix.name + ".rollout.jsonl",
    })
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    shutil.copyfile(rollout, prefix.parent / meta["rollout"])
    print(f"trace -> {prefix}.{{request.json,response.md,meta.json,rollout.jsonl}}")
    if outside:
        sys.exit(1)


if __name__ == "__main__":
    main()
