"""tools/privacy_check.py: the commit gate's two pattern layers, and --tree on a directory about to be uploaded."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "privacy_check.py"
HOME = "/home/" + "alice/project"  # split, so the gate does not stop this file


def run(*args, cwd=None, patterns="secretname"):
    env = {**os.environ, "PRIVATE_PATTERNS": patterns}
    r = subprocess.run([sys.executable, SCRIPT, *map(str, args)], cwd=cwd, env=env, capture_output=True, text=True)
    assert r.returncode in (0, 1), r.stderr
    return r.returncode, r.stdout + r.stderr


@pytest.fixture
def tree(tmp_path):
    (tmp_path / "out/data").mkdir(parents=True)
    (tmp_path / "out/README.md").write_text("One sentence.\n")
    return tmp_path / "out"


def test_a_clean_tree_passes_and_says_what_was_not_read(tree):
    (tree / "data/a.parquet").write_bytes(b"PAR1\0" + HOME.encode())
    code, text = run("--tree", tree)
    assert code == 0
    assert text.splitlines()[-1] == "OK: 0 findings; read: 1 text; not read (check by hand): 1 .parquet"


@pytest.mark.parametrize("name, body, where", [
    ("page.html", f"<p>hi</p>\n<!-- from {HOME}/build.py -->\n", "page.html:2: absolute Linux home path"),
    ("fig.svg", "<svg><!-- secretname --></svg>", "fig.svg:1: private literal"),
    ("data/myhost7_run.json", "{}", "data/myhost7_run.json (file name): --leak pattern"),
])
def test_text_comments_and_file_names_are_read(tree, name, body, where):
    (tree / name).write_text(body)
    code, text = run("--tree", tree, "--leak", "myhost[0-9]")
    assert code == 1 and where in text
    assert text.splitlines()[-1].startswith("FAIL: 1 findings")


def test_a_repository_says_its_history_was_not_read(tree):
    (tree / ".git").mkdir()
    (tree / ".git/COMMIT_EDITMSG").write_text("secretname\n")
    code, text = run("--tree", tree)
    assert code == 0 and "not read (check by hand): 1 git history with its commit messages" in text


def test_the_matched_value_is_not_printed(tree):
    (tree / "notes.txt").write_text("by secretname\n")
    code, text = run("--tree", tree)
    assert code == 1 and "secretname" not in text


def test_a_base64_payload_matches_nothing(tree):
    (tree / "fig.svg").write_text('<image href="data:image/png;base64,AAAA+secretname/BBBB=="/>')
    assert run("--tree", tree)[0] == 0
    (tree / "fig.svg").write_text('<image href="data:image/png;base64,AAAA=="/><!-- secretname -->')
    assert run("--tree", tree)[0] == 1


def test_jpeg_metadata_is_read_and_image_data_is_not(tree):
    comment = b"made by secretname"
    segment = b"\xff\xfe" + (len(comment) + 2).to_bytes(2, "big") + comment
    scan = b"\xff\xda\x00\x02 secretname \xff\xd9"
    (tree / "a.jpg").write_bytes(b"\xff\xd8" + scan)
    assert run("--tree", tree)[0] == 0
    (tree / "a.jpg").write_bytes(b"\xff\xd8" + segment + scan)
    code, text = run("--tree", tree)
    assert code == 1 and "a.jpg (JPEG metadata): private literal" in text


@pytest.mark.skipif(not (shutil.which("ffmpeg") and shutil.which("ffprobe")), reason="needs ffmpeg")
def test_video_tags_are_read(tree):
    make = ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=size=16x16:duration=0.1"]
    subprocess.run([*make, str(tree / "a.mp4")], check=True)
    assert run("--tree", tree)[0] == 0
    subprocess.run([*make, "-metadata", f"comment={HOME}/a.py", str(tree / "b.mp4")], check=True)
    code, text = run("--tree", tree)
    assert code == 1 and "b.mp4 (video tag): absolute Linux home path" in text and "a.mp4 (" not in text


def test_message_and_staged_still_gate(tmp_path):
    git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com"]
    subprocess.run([*git, "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / "msg").write_text("fix secretname's file\n")
    assert run("--message", tmp_path / "msg")[0] == 1
    (tmp_path / "a.md").write_text("fine\n/home/user/app and /home/<you>/x\n")
    subprocess.run([*git, "add", "a.md"], cwd=tmp_path, check=True)
    assert run("--staged", cwd=tmp_path)[0] == 0
    (tmp_path / "a.md").write_text(f"fine\n{HOME}\n")
    subprocess.run([*git, "add", "a.md"], cwd=tmp_path, check=True)
    code, text = run("--staged", cwd=tmp_path)
    assert code == 1 and "a.md:2: absolute Linux home path" in text
