"""research-review's save_thread.py: reply, scope check and trace from one session rollout."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "skills" / "research-review" / "scripts" / "save_thread.py"
THREAD = "01a00000-0000-7000-8000-000000000001"


def write_rollout(codex_home: Path, review_dir: Path, commands: list[str], finished: bool = True) -> Path:
    events = [
        {"type": "session_meta", "payload": {"id": THREAD, "cwd": str(review_dir)}},
        {"type": "turn_context", "payload": {"model": "gpt-test", "effort": "max", "cwd": str(review_dir),
                                             "sandbox_policy": {"type": "read-only"}}},
        *({"type": "event_msg", "payload": {"type": "item_completed", "item": {
            "type": "CommandExecution", "command": ["/bin/bash", "-lc", command],
            "cwd": review_dir.as_uri()}}} for command in commands),
        {"type": "event_msg", "payload": {"type": "item_completed", "item": {
            "type": "Extension", "kind": "web.search", "query": "venue guidelines"}}},
    ]
    if finished:
        events.append({"type": "event_msg", "payload": {"type": "task_complete",
                                                        "last_agent_message": "Score: 6/10\n"}})
    path = codex_home / "sessions" / "2026" / "01" / "01" / f"rollout-2026-01-01T00-00-00-{THREAD}.jsonl"
    path.parent.mkdir(parents=True)
    path.write_text("".join(json.dumps(event) + "\n" for event in events), encoding="utf-8")
    return path


def save(tmp_path: Path, *extra: str, prompt_text: str = "the prompt") -> subprocess.CompletedProcess:
    project = tmp_path / "project"
    project.mkdir(exist_ok=True)
    prompt = tmp_path / "logic_prompt.txt"
    prompt.write_text(prompt_text, encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--thread", "logic", "--thread-id", THREAD,
         "--prompt-file", str(prompt), "--out", str(project / "report"), *extra],
        cwd=project, capture_output=True, text=True,
        env={"PATH": "/usr/bin:/bin", "HOME": str(tmp_path), "CODEX_HOME": str(tmp_path / "codex")},
    )


def meta(tmp_path: Path) -> dict:
    run_dir = next((tmp_path / "project" / ".aris" / "traces" / "research-review").iterdir())
    assert (run_dir / "001-round-1-logic.rollout.jsonl").is_file()
    assert json.loads((run_dir / "001-round-1-logic.request.json").read_text())["prompt"].startswith("the prompt")
    return json.loads((run_dir / "001-round-1-logic.meta.json").read_text())


def test_a_thread_that_stayed_inside_is_saved_scope_complete(tmp_path: Path) -> None:
    review = tmp_path / "review"
    review.mkdir()
    (review / "main.pdf").write_bytes(b"%PDF")
    write_rollout(tmp_path / "codex", review, ["pdftotext -layout main.pdf - | sed -n 's/a/b/p'",
                                               f"cat {review}/main.pdf /etc/hostname"])
    result = save(tmp_path, "--review-dir", str(review), "--verdict", "6/10 almost")
    assert result.returncode == 0, result.stderr
    assert "model gpt-test, effort max, sandbox read-only" in result.stdout
    assert "2 commands, 1 web searches" in result.stdout
    assert (tmp_path / "project" / "report" / "logic_review.md").read_text() == "Score: 6/10\n"
    saved = meta(tmp_path)
    assert saved["review_input"] == "pdf" and saved["outside_paths"] == []
    assert saved["review_scope_complete"] is True and saved["commands"] == 2
    assert saved["reviewer_model"] == "gpt-test" and saved["verdict"] == "6/10 almost"


def test_a_file_opened_outside_the_review_directory_is_listed(tmp_path: Path) -> None:
    review = tmp_path / "review"
    review.mkdir()
    secret = tmp_path / "source" / "intro.tex"
    secret.parent.mkdir()
    secret.write_text("x", encoding="utf-8")
    write_rollout(tmp_path / "codex", review, ["cat ../source/intro.tex"])
    result = save(tmp_path, "--review-dir", str(review))
    assert result.returncode == 1
    assert str(secret) in result.stdout
    saved = meta(tmp_path)
    assert saved["review_scope_complete"] is False
    assert len(saved["outside_paths"]) == 1 and saved["outside_paths"][0].startswith(str(secret))


def test_a_file_the_prompt_names_is_not_outside(tmp_path: Path) -> None:
    review = tmp_path / "review"
    review.mkdir()
    (review / "main.tex").write_text("x", encoding="utf-8")
    (review / "main.pdf").write_bytes(b"%PDF")
    policy, neighbor = tmp_path / "policy.md", tmp_path / "notes.md"
    for path in (policy, neighbor):
        path.write_text("x", encoding="utf-8")
    write_rollout(tmp_path / "codex", review, [f"cat {tmp_path}/logic_prompt.txt", f"cat {policy}", f"cat {neighbor}"])
    result = save(tmp_path, "--review-dir", str(review), prompt_text=f"the prompt: follow {policy}. Then report.")
    assert result.returncode == 1
    saved = meta(tmp_path)
    assert len(saved["outside_paths"]) == 1 and saved["outside_paths"][0].startswith(str(neighbor))
    assert saved["review_input"] == "source"  # a copy of the source is not the PDF-only mode


def test_the_directory_the_prompt_lies_in_may_be_listed(tmp_path: Path) -> None:
    review = tmp_path / "review"
    review.mkdir()
    write_rollout(tmp_path / "codex", review, [f"ls -la {tmp_path}; ls ../; cat ../logic_prompt.txt"])
    result = save(tmp_path, "--review-dir", str(review))
    assert result.returncode == 0, result.stdout
    assert meta(tmp_path)["review_scope_complete"] is True


def test_a_thread_without_a_review_directory_is_recorded_as_unchecked(tmp_path: Path) -> None:
    review = tmp_path / "review"
    review.mkdir()
    write_rollout(tmp_path / "codex", review, ["ls"])
    assert save(tmp_path).returncode == 0
    saved = meta(tmp_path)
    assert saved["outside_paths"] is None and saved["review_input"] == "source"


def test_an_unfinished_thread_is_not_saved(tmp_path: Path) -> None:
    review = tmp_path / "review"
    review.mkdir()
    write_rollout(tmp_path / "codex", review, ["ls"], finished=False)
    result = save(tmp_path)
    assert result.returncode != 0 and "no completed turn" in result.stderr
    assert not (tmp_path / "project" / ".aris").exists()
