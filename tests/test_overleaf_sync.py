"""Tests for skills/overleaf-sync/scripts/overleaf_sync.sh, the sync for a clone that is itself the paper.

Overleaf is a local bare repository: git's `url.<base>.insteadOf` maps https://git.overleaf.com/ onto it. A
`git` wrapper first on PATH records every command line, so the tests can see what a process listing would.
"""

from __future__ import annotations

import os
import shutil
import stat
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "overleaf-sync" / "scripts" / "overleaf_sync.sh"
PROJECT = "0123456789abcdef01234567"
TOKEN = "olp_" + "T0kenForTheTestSuite"
GIT = shutil.which("git")

WRAPPER = f"""#!/usr/bin/env bash
printf '%s\\n' "$*" >> "$GIT_LOG"
config=()
args=("$@")
while [ "${{args[0]}}" = -c ]; do config+=("${{args[@]:0:2}}"); args=("${{args[@]:2}}"); done
if [ "${{args[0]}}" = fetch ]; then
  echo "fetch begins under $OVERLEAF_TEST_RUN" >> "$RUN_LOG"
  printf 'protocol=https\\nhost=git.overleaf.com\\n\\n' | {GIT} "${{config[@]}}" credential fill >> "$CREDENTIAL_LOG" 2>/dev/null
  sleep "${{SLOW_FETCH:-0}}"
fi
if [ "${{args[0]}}" = push ]; then bash -c "${{BEFORE_PUSH:-:}}"; fi
exec {GIT} "$@"
"""


class Overleaf:
    """A project with one commit on Overleaf (`remote`), our clone of it, and a co-author's clone."""

    def __init__(self, tmp: Path):
        self.tmp, self.remote = tmp, tmp / "overleaf" / PROJECT
        self.clone, self.web = tmp / PROJECT, tmp / "web"
        (tmp / "bin").mkdir()
        wrapper = tmp / "bin" / "git"
        wrapper.write_text(WRAPPER)
        wrapper.chmod(wrapper.stat().st_mode | stat.S_IXUSR)
        (tmp / "gitconfig").write_text(
            "[user]\n\tname = Test Author\n\temail = author@example.org\n"
            "[init]\n\tdefaultBranch = main\n"
            f'[url "file://{tmp}/overleaf/"]\n\tinsteadOf = https://git.overleaf.com/\n'
        )
        self.env = {
            "PATH": f"{tmp / 'bin'}:{os.environ['PATH']}", "HOME": str(tmp), "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": str(tmp / "gitconfig"), "GIT_LOG": str(tmp / "git.log"),
            "RUN_LOG": str(tmp / "run.log"), "CREDENTIAL_LOG": str(tmp / "credential.log"),
            "OVERLEAF_TEST_RUN": "one", "OVERLEAF_LOCK_WAIT": "60",
        }
        (tmp / "seed").mkdir()
        self.git(tmp / "seed", "init", "-q")
        self.commit(tmp / "seed", "first draft", **{"main.tex": "one\ntwo\nthree\n", "method.tex": "method\n"})
        self.git(tmp, "clone", "-q", "--bare", "seed", str(self.remote))
        self.git(tmp, "clone", "-q", f"https://git.overleaf.com/{PROJECT}", str(self.clone))
        self.git(tmp, "clone", "-q", str(self.remote), str(self.web))

    def git(self, cwd: Path, *args: str, check: bool = True) -> str:
        r = subprocess.run([GIT, *args], cwd=cwd, env=self.env, text=True, capture_output=True, check=False)
        assert not check or r.returncode == 0, r.stderr
        return r.stdout.strip()

    def commit(self, repo: Path, message: str, **files: str) -> str:
        for name, text in files.items():
            (repo / name).write_text(text)
            self.git(repo, "add", name)
        self.git(repo, "commit", "-q", "-m", message)
        return self.git(repo, "rev-parse", "HEAD")

    def web_edit(self, message: str, **files: str) -> str:
        sha = self.commit(self.web, message, **files)
        self.git(self.web, "push", "-q", "origin", "HEAD:main")
        return sha

    def start(self, *args: str, **env: str) -> subprocess.Popen:
        return subprocess.Popen(["bash", str(SCRIPT), *args, str(self.clone)], env={**self.env, **env}, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)

    def run(self, *args: str, **env: str) -> tuple[int, str]:
        p = self.start(*args, **env)
        out, _ = p.communicate(timeout=120)
        return p.returncode, out

    @property
    def head(self) -> str:
        return self.git(self.clone, "rev-parse", "HEAD")

    @property
    def on_overleaf(self) -> str:
        return self.git(self.remote, "rev-parse", "main")

    def overleaf_text(self, name: str) -> str:
        return self.git(self.remote, "show", f"main:{name}")

    def lock(self) -> Path:
        return self.clone / ".git" / "overleaf-sync.lock"

    def token_in_origin(self) -> str:
        self.git(self.clone, "remote", "set-url", "origin", f"https://git:{TOKEN}@git.overleaf.com/{PROJECT}")
        return (self.clone / ".git" / "config").read_text()


@pytest.fixture
def paper(tmp_path):
    return Overleaf(tmp_path)


def token_file(paper: Overleaf) -> str:
    path = paper.tmp / "token"
    path.write_text(TOKEN + "\n")
    return str(path)


def test_nothing_new_on_overleaf_pushes_without_rewriting_a_local_merge(paper):
    base = paper.head
    paper.commit(paper.clone, "main line", **{"main.tex": "one\ntwo\nthree, ours\n"})
    paper.git(paper.clone, "checkout", "-q", "-b", "side", base)
    paper.commit(paper.clone, "side line", **{"method.tex": "method, side\n"})
    paper.git(paper.clone, "checkout", "-q", "main")
    paper.git(paper.clone, "merge", "-q", "--no-edit", "side")
    merge = paper.head
    code, out = paper.run()
    assert code == 0, out
    assert paper.head == merge == paper.on_overleaf
    assert out.rstrip().endswith(f"==> remote tree equals HEAD {merge}")
    code, out = paper.run()  # nothing to do on either side
    assert code == 0 and paper.head == merge, out


def test_web_edits_are_rebased_under_ours_and_unstaged_work_stays(paper):
    paper.web_edit("web edit", **{"method.tex": "method, edited on the web\n"})
    paper.commit(paper.clone, "our edit", **{"main.tex": "one, ours\ntwo\nthree\n"})
    (paper.clone / "figure.tex").write_text("another session's figure\n")
    (paper.clone / "main.tex").write_text("one, ours\ntwo\nthree, half written\n")
    code, out = paper.run()
    assert code == 0, out
    assert paper.head == paper.on_overleaf and paper.head in out
    assert paper.overleaf_text("method.tex") == "method, edited on the web"
    assert paper.overleaf_text("main.tex") == "one, ours\ntwo\nthree"
    assert (paper.clone / "main.tex").read_text().endswith("three, half written\n")
    assert (paper.clone / "figure.tex").exists()


def test_web_edits_are_merged_when_a_rebase_would_drop_a_local_merge(paper):
    """An edit made inside the merge commit itself reaches Overleaf."""
    base = paper.head
    paper.commit(paper.clone, "main line", **{"main.tex": "one, ours\ntwo\nthree\n"})
    paper.git(paper.clone, "checkout", "-q", "-b", "side", base)
    paper.commit(paper.clone, "side line", **{"side.tex": "side\n"})
    paper.git(paper.clone, "checkout", "-q", "main")
    paper.git(paper.clone, "merge", "-q", "--no-commit", "--no-ff", "side")
    paper.commit(paper.clone, "merge, with an edit of its own", **{"inside.tex": "written in the merge\n"})
    merge = paper.head
    paper.web_edit("web edit", **{"method.tex": "method, edited on the web\n"})
    code, out = paper.run()
    assert code == 0, out
    assert paper.overleaf_text("inside.tex") == "written in the merge"
    assert paper.overleaf_text("method.tex") == "method, edited on the web"
    assert paper.git(paper.clone, "merge-base", merge, "HEAD") == merge, "the local commits keep their shas"


def test_conflict_stops_names_the_step_and_pushes_nothing(paper):
    web = paper.web_edit("web edit", **{"main.tex": "one, web\ntwo\nthree\n"})
    paper.commit(paper.clone, "our edit", **{"main.tex": "one, ours\ntwo\nthree\n"})
    code, out = paper.run()
    assert code == 1
    assert "OVERLEAF NOT SYNCED" in out and "failed at: rebase" in out
    assert paper.on_overleaf == web
    assert not paper.lock().exists()
    code, out = paper.run()
    assert code == 1 and "a rebase stopped halfway" in out and "belongs to the session whose sync stopped there" in out
    code, out = paper.run("--check")
    assert code == 0 and "halfway      a rebase stopped halfway" in out


def test_staged_change_stops_the_sync_and_stays_staged(paper):
    before = paper.on_overleaf
    paper.commit(paper.clone, "our edit", **{"method.tex": "method, ours\n"})
    (paper.clone / "main.tex").write_text("one\ntwo\nthree, staged\n")
    paper.git(paper.clone, "add", "main.tex")
    code, out = paper.run()
    assert code == 1 and "staged but uncommitted" in out and "main.tex" in out
    assert paper.git(paper.clone, "diff", "--cached", "--name-only") == "main.tex"
    assert paper.on_overleaf == before


def test_uncommitted_edit_that_clashes_with_a_web_edit_is_reported(paper):
    paper.web_edit("web edit", **{"main.tex": "one, web\ntwo\nthree\n"})
    (paper.clone / "main.tex").write_text("one, half written\ntwo\nthree\n")
    code, out = paper.run()
    assert code == 0 and "WARN: unresolved conflict in main.tex" in out and "find whose it" in out
    text = (paper.clone / "main.tex").read_text()
    assert text.index("Updated upstream") < text.index("one, web") < text.index("one, half written") < text.index(
        "Stashed changes"), "the two sides are named the way the script names them"
    assert paper.git(paper.clone, "stash", "list")
    code, out = paper.run()
    assert code == 1 and "unresolved conflict in main.tex" in out and "find whose it" in out
    (paper.clone / "main.tex").write_text("one, web and half written\ntwo\nthree\n")
    assert "git restore --staged <file>" in out
    paper.git(paper.clone, "restore", "--staged", "main.tex")
    code, out = paper.run()
    assert code == 0 and "WARN" not in out, out
    assert (paper.clone / "main.tex").read_text().startswith("one, web and half written")


def test_check_only_reads(paper):
    paper.web_edit("web edit", **{"method.tex": "method, edited on the web\n"})
    paper.commit(paper.clone, "our edit", **{"main.tex": "one, ours\ntwo\nthree\n"})
    (paper.clone / "main.tex").write_text("one, ours\ntwo\nthree, half written\n")
    (paper.clone / "staged.tex").write_text("staged\n")
    paper.git(paper.clone, "add", "staged.tex")
    config = paper.token_in_origin()
    head, status, remote = paper.head, paper.git(paper.clone, "status", "--porcelain"), paper.on_overleaf
    code, out = paper.run("--check", OVERLEAF_TOKEN_FILE=token_file(paper))
    assert code == 0, out
    lines = dict(line.split(maxsplit=1) for line in out.splitlines() if line[:1].isalpha())
    assert lines["HEAD"].startswith(head) and lines["Overleaf"].startswith(remote)
    assert "to push      1 commits" in out and "to pull      1 commits" in out
    assert "staged       staged.tex" in out and "not staged   main.tex" in out
    assert "NOT SET in this clone" in lines["identity"]
    assert "next sync removes it" in lines["token"] and TOKEN not in out
    assert (paper.head, paper.git(paper.clone, "status", "--porcelain"), paper.on_overleaf) == (head, status, remote)
    assert (paper.clone / ".git" / "config").read_text() == config
    assert not paper.lock().exists()


@pytest.mark.parametrize("option, code", [("--check", 0), ("--chekc", 2)])
def test_an_option_after_the_clone_never_syncs(paper, option, code):
    paper.commit(paper.clone, "our edit", **{"main.tex": "one, ours\ntwo\nthree\n"})
    before = paper.head, paper.on_overleaf
    done = subprocess.run(["bash", str(SCRIPT), str(paper.clone), option], env=paper.env, text=True,
                          capture_output=True, check=False)
    assert done.returncode == code, done.stdout + done.stderr
    assert ("to push      1 commits" in done.stdout) == (code == 0)
    assert (paper.head, paper.on_overleaf) == before



def test_two_syncs_at_once_run_one_after_the_other(paper):
    paper.web_edit("web edit", **{"method.tex": "method, edited on the web\n"})
    paper.commit(paper.clone, "our edit", **{"main.tex": "one, ours\ntwo\nthree\n"})
    runs = [paper.start(SLOW_FETCH="0.5", OVERLEAF_TEST_RUN=name) for name in ("one", "two")]
    for p in runs:
        out, _ = p.communicate(timeout=120)
        assert p.returncode == 0, out
        assert paper.head in out
    fetches = [line.split()[-1] for line in (paper.tmp / "run.log").read_text().splitlines()]
    first = fetches[0]
    assert set(fetches) == {"one", "two"}
    assert fetches == sorted(fetches, key=lambda run: run != first), "the two runs' fetches interleave"
    assert paper.head == paper.on_overleaf and not paper.lock().exists()


def test_lock_of_a_live_run_is_waited_for_and_of_a_dead_one_is_cleared(paper):
    host = subprocess.run(["bash", "-c", "echo $HOSTNAME"], text=True, capture_output=True, check=True).stdout.strip()
    paper.commit(paper.clone, "our edit", **{"main.tex": "one, ours\ntwo\nthree\n"})
    paper.lock().write_text(f"{host} {os.getpid()}\n")
    code, out = paper.run(OVERLEAF_LOCK_WAIT="1")
    assert code == 1 and "another sync of this clone is running" in out and "OVERLEAF NOT SYNCED" in out
    assert paper.lock().exists()
    dead = subprocess.Popen(["true"])
    dead.wait()
    paper.lock().write_text(f"{host} {dead.pid}\n")
    code, out = paper.run()
    assert code == 0 and paper.head == paper.on_overleaf, out
    paper.lock().write_text("another-machine 1\n")
    code, out = paper.run(OVERLEAF_LOCK_WAIT="1")
    assert code == 1, "a run on another machine cannot be probed, so it is waited for"
    old = time.time() - 3600
    os.utime(paper.lock(), (old, old))
    assert paper.run()[0] == 0


def test_token_is_on_no_command_line_and_leaves_origin(paper):
    paper.commit(paper.clone, "our edit", **{"main.tex": "one, ours\ntwo\nthree\n"})
    paper.token_in_origin()
    (paper.tmp / "git.log").unlink(missing_ok=True)
    code, out = paper.run(OVERLEAF_TOKEN_FILE=token_file(paper))
    assert code == 0, out
    assert "removed the token from this clone's remote.origin.url" in out
    assert TOKEN not in out
    assert TOKEN not in (paper.tmp / "git.log").read_text(), "a process listing would show the token"
    assert f"password={TOKEN}\n" in (paper.tmp / "credential.log").read_text(), "git still gets it, from the helper"
    assert paper.git(paper.clone, "remote", "get-url", "origin", check=False)
    assert TOKEN not in (paper.clone / ".git" / "config").read_text()
    code, out = paper.run(OVERLEAF_TOKEN_FILE=token_file(paper))
    assert code == 0 and "removed the token" not in out


def test_only_copy_of_the_token_is_kept_when_nothing_else_authenticates(paper):
    config = paper.token_in_origin()
    paper.remote.rename(paper.remote.with_name("unreachable"))
    code, out = paper.run()
    assert code == 1 and "failed at: fetch" in out
    assert "OVERLEAF_TOKEN_FILE" in out and "may be the only copy" in out and TOKEN not in out
    assert (paper.clone / ".git" / "config").read_text() == config
    # the command it prints does move the token
    line = next(l for l in out.splitlines() if "umask 077" in l).strip()
    line = line.replace("<clone>", str(paper.clone)).replace("<file>", str(paper.tmp / "moved"))
    subprocess.run(["bash", "-c", line], env=paper.env, check=True)
    assert (paper.tmp / "moved").read_text().strip() == TOKEN


def test_usage_and_empty_token_file(paper):
    assert subprocess.run(["bash", str(SCRIPT)], capture_output=True, check=False).returncode == 2
    empty = paper.tmp / "empty"
    empty.touch()
    code, out = paper.run(OVERLEAF_TOKEN_FILE=str(empty))
    assert code == 1 and "empty or missing" in out


def test_web_edit_during_the_run_says_run_again_and_the_next_run_syncs(paper):
    paper.commit(paper.clone, "our edit", **{"main.tex": "one, ours\ntwo\nthree\n"})
    paper.commit(paper.web, "web edit", **{"method.tex": "method, edited on the web\n"})
    late = f"{GIT} -C {paper.web} push -q origin HEAD:main"
    code, out = paper.run(BEFORE_PUSH=late)
    assert code == 1 and "failed at: push" in out and "run the sync again; never force" in out
    assert paper.overleaf_text("method.tex") == "method, edited on the web"
    code, out = paper.run()
    assert code == 0 and paper.head == paper.on_overleaf, out
    assert paper.overleaf_text("main.tex") == "one, ours\ntwo\nthree"


def test_a_push_reported_as_failed_that_landed_is_a_sync(paper):
    """Overleaf folds it into a commit of its own; the trees say it landed."""
    paper.commit(paper.clone, "our edit", **{"main.tex": "one, ours\ntwo\nthree\n"})
    paper.commit(paper.web, "Update on Overleaf.", **{"main.tex": "one, ours\ntwo\nthree\n"})
    code, out = paper.run(BEFORE_PUSH=f"{GIT} -C {paper.web} push -q origin HEAD:main")
    assert code == 0 and f"as Overleaf's own commit {paper.on_overleaf}" in out, out


def test_overleaf_gone_after_the_push_does_not_claim_the_trees_differ(paper):
    paper.commit(paper.clone, "our edit", **{"main.tex": "one, ours\ntwo\nthree\n"})
    code, out = paper.run(BEFORE_PUSH=f"mv {paper.remote} {paper.remote}.away")
    assert code == 1 and "it may have landed" in out and "remote tree differs" not in out


@pytest.fixture
def refusing(paper):
    """Overleaf as a server that answers every request with one status and one line of text."""
    answer = {}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(answer["status"])
            if answer["status"] == 401:
                self.send_header("WWW-Authenticate", 'Basic realm="Git"')
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(answer["text"].encode())

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    config = paper.tmp / "gitconfig"
    config.write_text(config.read_text().replace(f"file://{paper.tmp}/overleaf/", f"http://127.0.0.1:{server.server_port}/"))
    yield answer
    server.shutdown()


@pytest.mark.parametrize(
    ("status", "text", "advice"),
    [
        (401, "Enter your Git authentication token in the password field", "does not accept this token"),
        (401, "", "does not accept this token"),
        (403, "", "the token was accepted and this project refused it"),
        (403, "error: forbidden", "we hold reviewer rights only"),
    ],
)
def test_a_refusal_says_what_to_do(paper, refusing, status, text, advice):
    refusing.update(status=status, text=text)
    code, out = paper.run(OVERLEAF_TOKEN_FILE=token_file(paper))
    assert code == 1 and advice in out and "failed at: fetch" in out, out
    assert out.count("\n  the token was") + out.count("\n  Overleaf does") + out.count("\n  we hold") == 1
    assert TOKEN not in out


def test_clone_uses_the_token_file_and_leaves_no_token_behind(paper):
    (paper.tmp / "git.log").unlink(missing_ok=True)
    env = {**paper.env, "OVERLEAF_TOKEN_FILE": token_file(paper)}
    new = paper.tmp / "papers" / PROJECT

    def clone(*args):
        r = subprocess.run(["bash", str(SCRIPT), "--clone", *args], env=env, text=True, capture_output=True, check=False)
        return r.returncode, r.stdout + r.stderr

    code, out = clone(PROJECT, str(new))
    assert code == 0, out
    assert (new / "main.tex").exists() and "trees        equal" in out and "identity     NOT SET" in out
    config = (new / ".git" / "config").read_text()
    assert f"url = https://git.overleaf.com/{PROJECT}\n" in config and "credential" not in config
    assert TOKEN not in out + config + (paper.tmp / "git.log").read_text()
    code, out = clone("f" * 24, str(paper.tmp / "none"))
    assert code == 1 and "not cloned: " + "f" * 24 in out and not (paper.tmp / "none").exists()
    assert clone("https://www.overleaf.com/project/" + PROJECT, str(paper.tmp / "none"))[0] == 2
    assert clone(PROJECT)[0] == 2
    del env["OVERLEAF_TOKEN_FILE"]
    code, out = clone("f" * 24, str(paper.tmp / "none"))
    assert code == 1 and "OVERLEAF_TOKEN_FILE is not set" in out
