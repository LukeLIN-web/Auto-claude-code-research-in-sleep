"""skills/research-review/scripts/run_threads.sh against a fake `codex` on PATH."""
import json
import os
import subprocess
import time
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/research-review/scripts/run_threads.sh"

# The prompt's first word picks what the fake does; the events are the ones the real CLI writes.
FAKE_CODEX = r'''#!/usr/bin/env python3
import json, os, sys, time
prompt = sys.stdin.read()
reply = sys.argv[sys.argv.index("-o") + 1]
with open(os.environ["FAKE_LOG"], "a") as log:
    log.write(json.dumps({"argv": sys.argv[1:], "prompt": prompt, "at": time.time(), "pid": os.getpid()}) + "\n")
def event(**fields):
    print(json.dumps(fields, separators=(",", ":")), flush=True)
case = prompt.split()[0]
if case == "no-login":
    sys.exit("Error: Not logged in. Run `codex login` or set CODEX_API_KEY.")
event(type="thread.started", thread_id="id-" + os.path.basename(reply).split(".")[0])
event(type="turn.started")
if case in ("refused", "retrying"):
    event(type="error", message="Reconnecting... 1/5 (unexpected status 401 Unauthorized)")
    event(type="item.completed", item={"id": "item_0", "type": "error", "message": "Falling back"})
    if case == "retrying":
        event(type="error", message="Reconnecting... 2/5 (unexpected status 401 Unauthorized)")
        time.sleep(60)
    event(type="turn.failed", error={"message": "401 token_revoked"})
    sys.exit(1)
event(type="item.completed", item={"id": "item_0", "type": "reasoning", "text": "reading"})
time.sleep(2)
if case == "dies":
    sys.exit("killed")
with open(reply, "w") as f:
    f.write("the reply\n")
event(type="turn.completed", usage={"output_tokens": 3})
'''


@pytest.fixture
def review(tmp_path, monkeypatch):
    """Run the script; .prompt(name, text) writes a prompt file, .calls() is what the fake codex received."""
    fake = tmp_path / "bin" / "codex"
    fake.parent.mkdir()
    fake.write_text(FAKE_CODEX)
    fake.chmod(0o755)
    monkeypatch.setenv("PATH", f"{fake.parent}:{os.environ['PATH']}")
    monkeypatch.setenv("FAKE_LOG", str(tmp_path / "calls.jsonl"))
    monkeypatch.setenv("CODEX_EXEC_LAUNCH_STAGGER_SEC", "3")
    (tmp_path / "repo").mkdir()

    class Review:
        out = tmp_path / "out (1)"

        def prompt(self, name, text):
            path = tmp_path / f"{name}_prompt.txt"
            path.write_text(text)
            return str(path)

        def run(self, *args, script=SCRIPT):
            return subprocess.run(["bash", str(script), *map(str, args)], capture_output=True, text=True, cwd=tmp_path)

        def launch(self, *prompts, **kwargs):
            return self.run(tmp_path / "repo", self.out, "max", *prompts, **kwargs)

        def calls(self):
            return [json.loads(line) for line in (tmp_path / "calls.jsonl").read_text().splitlines()]

    return Review()


def test_two_threads_start_apart_with_the_documented_command_and_wait_returns_the_reply(review, tmp_path):
    result = review.launch(review.prompt("logic", "works logic\n"), review.prompt("structure", "works structure\n"))

    assert result.returncode == 0, result.stderr
    assert result.stdout == "logic id-logic\nstructure id-structure\n"
    first, second = review.calls()
    assert first["prompt"] == "works logic\n"
    assert second["prompt"] == "works structure\n"
    assert second["at"] - first["at"] >= 2  # the 3 s set above, less the clock's rounding to whole seconds
    assert first["argv"] == [
        "exec", "--skip-git-repo-check", "--json", "--cd", str(tmp_path / "repo"), "--sandbox", "read-only",
        "--disable", "memories", "-c", 'model_reasoning_effort="max"',
        "-o", str(review.out / "logic.last_message.md"), "-",
    ]

    waited = review.run("wait", review.out, "structure")
    assert waited.returncode == 0, waited.stderr
    assert waited.stdout.splitlines() == [
        '{"type":"turn.completed","usage":{"output_tokens":3}}', f"reply: {review.out}/structure.last_message.md"]


def test_a_relative_output_directory_and_a_named_model(review, tmp_path):
    result = review.run("-m", "some-model", "repo", "here", "xhigh", review.prompt("verdict", "works"))

    assert result.stdout == "verdict id-verdict\n"
    argv = review.calls()[0]["argv"]
    assert argv[argv.index("-m") + 1] == "some-model"
    assert argv[argv.index("-o") + 1] == str(tmp_path / "here" / "verdict.last_message.md")
    assert review.run("wait", "here", "verdict").returncode == 0


@pytest.mark.parametrize("case, why", [("no-login", "Not logged in"), ("refused", "401 token_revoked")])
def test_a_thread_that_does_not_start_says_why_and_the_next_is_not_sent(review, case, why):
    result = review.launch(review.prompt("logic", case), review.prompt("structure", "works"))

    assert result.returncode == 1
    assert "logic did not start" in result.stderr and why in result.stderr
    assert result.stdout == ""
    assert len(review.calls()) == 1


def test_a_thread_still_retrying_at_the_limit_is_stopped(review, tmp_path):
    impatient = tmp_path / "run_threads.sh"
    impatient.write_text(SCRIPT.read_text().replace("START_LIMIT=45", "START_LIMIT=3"))

    result = review.launch(review.prompt("logic", "retrying"), script=impatient)

    assert result.returncode == 1
    assert "401 Unauthorized" in result.stderr
    time.sleep(0.5)
    assert not Path(f"/proc/{review.calls()[0]['pid']}").exists()


def test_wait_reports_a_thread_that_died_midway(review):
    assert review.launch(review.prompt("logic", "dies")).returncode == 0

    waited = review.run("wait", review.out, "logic")
    assert waited.returncode == 1
    assert "logic ended without a reply: killed" in waited.stderr


def test_a_name_still_running_is_not_launched_over(review):
    prompt = review.prompt("logic", "works")
    assert review.launch(prompt).returncode == 0

    again = review.launch(prompt)
    assert again.returncode == 1 and "already running" in again.stderr
    assert review.run("wait", review.out, "logic").returncode == 0
    assert len(review.calls()) == 1


def test_bad_arguments_launch_nothing(review, tmp_path):
    empty = review.prompt("logic", "")
    assert "no prompt in" in review.launch(empty).stderr
    assert "no directory" in review.run(tmp_path / "gone", review.out, "max", empty).stderr
    assert "usage" in review.launch().stderr
    assert "the name is the prompt file's" in review.run("wait", review.out, "logic").stderr
    assert not (tmp_path / "calls.jsonl").exists()
