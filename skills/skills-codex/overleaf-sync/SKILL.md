---
name: overleaf-sync
description: "Two-way sync between a local paper directory and an Overleaf project, so ARIS audit/edit workflows stay on the local copy while collaborators edit in the Overleaf web UI. Use when user says \"同步 overleaf\", \"overleaf sync\", \"推送到 overleaf\", \"connect overleaf\", \"Overleaf 桥接\", \"pull overleaf\", \"push overleaf\", or wants to bridge their ARIS paper directory with an Overleaf project."
argument-hint: "[setup <project-id> | pull | push | status]"
allowed-tools: Bash(*), Read, Grep, Glob, Edit, Write
---

# Overleaf Sync

Bridge a local paper directory with an Overleaf project so that:

- **You** can keep editing in the Overleaf web UI (or share editing access with collaborators)
- **ARIS** can read your changes, run audits (`/paper-claim-audit`, `/citation-audit`, `/auto-paper-improvement-loop`), and push fixes back

This uses the official **Overleaf Git bridge** (Premium feature). The agent **never sees your authentication token** — you do the one-time auth manually so the token lives in macOS Keychain, not in chat history or `.git/config`.

## When to Use This Skill

- You want to use Overleaf as the editing surface (better collaboration, shared with team) but still run ARIS pipelines locally
- You want to take an existing local ARIS paper and push it to Overleaf for a co-author to edit
- A collaborator made changes in Overleaf and you want to pull + diff them before continuing local work

## Constants

- **CLONE_DIR_DEFAULT** = `paper-overleaf` (sibling of existing `paper/`, NOT inside `paper/`)
- **CREDENTIAL_HELPER** = `osxkeychain` (macOS) / `manager` (Windows) / `cache` (Linux fallback)
- **TOKEN_HANDLING** = **NEVER write token to disk, env var, or chat**. User pastes it once into the terminal credential prompt; the OS keychain stores it from then on.

## Architecture

```
┌─────────────────┐       git pull/push      ┌─────────────────┐
│  Local paper/   │ ◄─── rsync ──── ►       │ paper-overleaf/ │ ◄──► Overleaf web
│  (ARIS audits)  │                          │ (git bridge)    │     (collaborators)
└─────────────────┘                          └─────────────────┘
```

The `paper-overleaf/` directory is a **git clone of the Overleaf project**. The `paper/` directory is the working copy where ARIS skills run. They are kept in sync via `rsync`.

**Single-source-of-truth rule**: at any given time, treat *one* of them as authoritative for active editing. Switch directions explicitly with `pull` or `push`, and run a `status` check before either to surface unexpected divergence.

### Shared-clone layout: the clone is the paper

When the Overleaf clone itself is the paper directory and several sessions write into it (generators
regenerating tables and figures, agents editing sections), there is no `paper/` mirror and no rsync, and
`git add -A` would push other sessions' half-finished work. Each author adds and commits only their own
files, then syncs with `$ARIS_REPO/skills/overleaf-sync/scripts/overleaf_sync.sh <clone>...`: fetch, autostash rebase over web edits,
push, then fetch again and compare trees. It never adds or commits, refuses to run while something is
staged but uncommitted, and confirms a push only by the remote tree (with a token URL "ahead N" is
stale, and Overleaf can accept a push whose reply never arrives). Auth is `OVERLEAF_TOKEN_FILE` or the
credential helper above.

Rules for this layout:

- **Where the clone lives.** Under the paper folder of the repository the paper belongs to, listed in that
  repository's `.gitignore`. A paper that belongs to no repository is not cloned into one: it goes beside
  the repositories.
- **The clone holds the manuscript only** (user 2026-08-01): `.tex`, `figures/`, `tables/` and the
  bibliography files. Work products (review logs and state JSON, claim-audit reports, rendered HTML, scratch
  scripts, build output) live outside it. Before a skill that writes products (`/auto-review-loop`,
  `/paper-claim-audit`, `/citation-audit`, `/render-html`), check that the working directory is not the
  clone (one run from the clone once pushed its review stage to Overleaf), and glance at
  `git -C <clone> status --short` afterwards; `.gitignore` is a backstop, not a permission. A work product
  committed by mistake is removed by path (`git commit -- <paths>`), never in a sweep that takes other
  sessions' work with it.
- **A token in a clone URL.** `git clone https://git:$tok@...` writes the token into `origin`; right after
  cloning, `git -C <clone> remote set-url origin https://git.overleaf.com/<id>`, and pass the token URL
  explicitly when pushing.
- **Commit identity per clone.** A machine's global git identity may be someone else's. Set `user.name` and
  `user.email` in the new clone's own `.git/config`, so a commit from any machine is credited right. Pushed
  history is not rewritten.
- **Add your own files, commit, then sync at once, without asking** (user 2026-08-24; 2026-11-10「推. 记住
  以后都自动推」). `git -C <clone> add <the files you changed>` (never `add -A`: the clone is a shared work
  tree, often holding figures and tables another session regenerated and its work in progress), commit,
  run the sync script, check that the remote equals the local HEAD, and give the pushed sha in the reply.
  This covers the clone only; a project repository still pushes when its own rules say. The *push*
  sub-command's confirmation gate is for the mirror layout above.
- **Build and figure scripts never push** (user 2026-07-30「不sync了他坏了」; do not add it back). Pushing is a
  step of its own; while Overleaf times out, commit in the clone and push later.
- **Do not `git add` while another session's sync is running**: the index is shared and your file rides in
  its step. If it happened, `git restore --staged <your files>`; never `rebase --continue` for the other
  session.
- **After an autostash conflict** the rebase directory is gone and only `git status` shows the `UU` file
  with `<<<<<<< Updated upstream`. Before resolving, find whose change the work-tree side is: another
  session's uncommitted text, or a version finished long ago and never committed, which co-authors have
  therefore never seen.
- **Only the remote tree says whether a push landed.** With a token URL, `refs/remotes/origin/main` does not
  move and `ahead N` stays after a successful push, and a bare `git fetch` fails (no credential in the
  config). Compare `git ls-remote "https://git:${tok}@git.overleaf.com/<id>" main` with
  `git -C <clone> rev-parse HEAD`, then `git -C <clone> update-ref refs/remotes/origin/main <sha>`. A push
  reported as failed may have landed: Overleaf folds it into its own `Update on Overleaf.` commit and the
  reply is lost. `git diff --quiet <local HEAD> <remote sha>`: with equal trees, rebase to realign (the
  local commits drop as already upstream; the tree stays, their messages go). Never force or "fix" the
  remote.
- **A 403 is the project, not the token.** Probe with a fake token beside the real one:

  ```bash
  export GIT_TERMINAL_PROMPT=0
  git ls-remote "https://git:olp_0000000000000000000000000000000000@git.overleaf.com/<id>"
  git ls-remote "https://git:${tok}@git.overleaf.com/<id>"
  ```

  The fake token gets a 401-style challenge ("Enter your Git authentication token"). The real token getting
  the same challenge means it is dead. The real token getting `error: 403` with no challenge means the
  credential was accepted and authorization refused, at the project level (2026-08-10: on a new project
  both old tokens could `ls-remote` and `push --dry-run`); new tokens will not help. Ask the user for
  another project id to try before assuming the token or the plan is broken. A collaborator's shared
  project where we hold reviewer rights only answers a push with `remote: error: forbidden` until the
  owner shares edit access again.

## Sub-commands

### `setup <project-id>` — one-time

Sets up the bridge for a new Overleaf project. **The user runs this in their own terminal, never through the agent.** The skill ships with a hardened setup script that:

1. Refuses to run unless stdin/stdout are a TTY (won't run inside an agent harness)
2. Reads the token from a hidden prompt (no chat history, no shell history)
3. Strips the token from the remote URL immediately after cloning
4. Primes the OS keychain so subsequent agent operations are auth-free
5. **Auto-installs a `pre-commit` hook in `paper-overleaf/.git/hooks/` that refuses to commit any blob containing the token pattern `olp_[A-Za-z0-9]{20,}`** — a hard technical block, not a behavioral rule

The agent's only role here is to print the user instruction:

```
Run this in your own terminal (NOT through me):

    bash <ARIS_REPO>/tools/overleaf_setup.sh <project-id-or-url>

When it finishes, tell me "setup done" and I'll verify.
```

After the user reports "setup done", the agent verifies (token-free):

```bash
cd paper-overleaf
git remote -v                    # must show URL WITHOUT token
git config --get credential.helper
git fetch && git log --oneline -3   # must succeed without prompting
ls .git/hooks/pre-commit         # must exist
bash <ARIS_REPO>/tools/overleaf_audit.sh .   # must report "Audit clean"
```

If `paper-overleaf/` exists but is empty (new Overleaf project), the agent then mirrors local `paper/` into it (see `push` workflow).

### `pull` — before each editing session

```bash
cd paper-overleaf && git pull --ff-only

# Show what changed since last pull
LAST=$(git rev-parse HEAD@{1})
git diff --stat $LAST..HEAD
git diff $LAST..HEAD -- 'sec/*.tex'        # detailed view for prose changes
```

**Diff protocol — DO NOT blindly merge into local `paper/`.** Overleaf edits frequently include:

- **Half-finished sentences** (collaborator clicked save mid-thought)
- **Typos** that aren't in canonical references (`Lrage` for `Large`)
- **Commented-out blocks** that may be intentional or may be a stash
- **Number changes** that should re-trigger `/paper-claim-audit`
- **Cite key changes** that should re-trigger `/citation-audit`

For each diff hunk, decide one of:

| Hunk character | Action |
|----------------|--------|
| Clean editorial improvement | Sync into `paper/`, no audit needed |
| Numerical / claim change | Sync, then re-run `/paper-claim-audit` |
| New `\cite{...}` | Sync, then re-run `/citation-audit` |
| Half-sentence / obvious typo | Flag to user, do NOT auto-sync |
| New section / restructure | Stop, ask user before syncing |

After deciding per-hunk:

```bash
# Sync only the files the user approved into local paper/
rsync -av paper-overleaf/sec/0.abstract.tex paper/sec/0.abstract.tex
# (or use Edit tool for surgical changes that skip half-sentences)
```

### `push` — after local editing

Use after ARIS skills have edited `paper/` and you want collaborators on Overleaf to see the changes.

```bash
# 1. Always pull first to surface remote drift
cd paper-overleaf && git pull --ff-only

# 2. If pull was a no-op, sync local paper → paper-overleaf
rsync -av --delete \
  --exclude='.git' --exclude='.DS_Store' \
  --exclude='*.aux' --exclude='*.log' --exclude='*.bbl' --exclude='*.blg' \
  --exclude='*.fls' --exclude='*.fdb_latexmk' --exclude='*.out' \
  --exclude='*.synctex.gz' --exclude='*.toc' \
  paper/ paper-overleaf/

# 3. Show what would be pushed
git status --short
git diff --stat

# 4. Commit + push
git add -A
git commit -m "<descriptive message — what ARIS changed and why>"
git push
```

**Commit message protocol**: include the ARIS skill that produced the change so collaborators on Overleaf understand provenance. Examples:

- `paper-write: regenerated sec/3.assurance after audit cascade refactor`
- `citation-audit: fix 14 metadata entries (madaan2023, lee2024, ...)`
- `paper-claim-audit: correct sec/5 numbers vs results/run_2026_04_19.json`

**Confirmation gate**: `push` writes to a shared resource. ALWAYS show the user `git diff --stat` (and a representative hunk for prose changes) before running `git push`. Wait for explicit confirmation unless the user said `auto: true` upfront.

### `status` — diagnostic

```bash
cd paper-overleaf
git fetch
echo "=== Remote-vs-local divergence ==="
git log --oneline HEAD..origin/master    # remote ahead
git log --oneline origin/master..HEAD    # local ahead
echo "=== paper/ vs paper-overleaf/ divergence ==="
diff -rq --brief paper/ paper-overleaf/ 2>/dev/null \
  | grep -v "Only in paper/.*\.\(aux\|log\|out\|fls\|fdb_latexmk\|bbl\|blg\|synctex\|toc\)" \
  | grep -v "Only in paper-overleaf/.git" \
  | grep -v "DS_Store"
```

Three-way state assessment:

| Remote ahead? | paper/ vs paper-overleaf/ differ? | Meaning | Recommended action |
|:-------------:|:---------------------------------:|---------|--------------------|
| No  | No  | Clean       | Nothing to do |
| Yes | No  | Overleaf has new edits | Run `pull`, then re-run status |
| No  | Yes | Local ARIS edits unsynced | Run `push` |
| Yes | Yes | Diverged — needs merge | Stop, surface to user, do NOT auto-resolve |

## Conflict Resolution

If `git pull --ff-only` fails because of true divergence:

1. **Do not** run `git pull` (which would auto-merge).
2. **Do not** run `git reset --hard` or `git push --force` (destructive).
3. Show the user `git log origin/master ^HEAD` (their Overleaf commits) and `git log HEAD ^origin/master` (local ARIS commits).
4. Ask the user which side to take per file, or to manually merge in Overleaf and then re-pull.

## Token Security — Defense in Depth

Behavioral rules alone are not enough — the next agent reading this skill might forget them. The skill therefore relies on **technical guards** that hold even if the agent misbehaves:

| Layer | Guard | Where enforced |
|-------|-------|---------------|
| 1. Setup | `overleaf_setup.sh` refuses to run without an interactive TTY (agents don't have one) | `tools/overleaf_setup.sh` |
| 2. Input | Token is read by `read -s` (hidden prompt, no shell history, never enters chat) | `tools/overleaf_setup.sh` |
| 3. Storage | Token goes straight into OS keychain via `git credential approve`; remote URL is stripped to a token-free form | `tools/overleaf_setup.sh` |
| 4. Commits | `paper-overleaf/.git/hooks/pre-commit` greps staged content for `olp_[A-Za-z0-9]{20,}` and aborts | auto-installed by setup script |
| 5. Audit | `overleaf_audit.sh` scans working tree, remote URLs, git history, credential files | `tools/overleaf_audit.sh` |

Behavioral rules (still apply, but secondary):

- **Never** ask the user to paste a token into chat. If they do anyway: (a) acknowledge it, (b) tell them to revoke it at https://www.overleaf.com/user/settings, (c) recover via keychain if already primed.
- **Never** write a token to a file (`.env`, `.netrc`, `tools/*.sh`, etc.) committed to any repo.
- **Never** include a token in a `git remote -v` URL — strip it after clone.
- On `401 Unauthorized` from push/pull, tell the user the keychain entry expired and to re-run `overleaf_setup.sh`. Do **not** ask for a fresh token.

## Mutual-Exclusion Rule

The single biggest source of pain in two-way sync is **simultaneous editing on both sides**.

- If the user is in an active Overleaf editing session, ARIS skills should **read-only** access `paper/` until the user runs `/overleaf-sync pull`.
- If ARIS is in the middle of `/auto-paper-improvement-loop` or `/paper-write`, the user should pause Overleaf editing until the loop finishes and `/overleaf-sync push` is run.

When in doubt, run `status` first.

## Output Contract

- `paper-overleaf/` directory at repo root, git clone of Overleaf project (origin URL has NO token)
- `paper/` directory unchanged in role — still the ARIS working copy
- Each `pull`/`push` operation: a one-line summary back to the user (commits pulled / pushed, file count, link to Overleaf project URL)

## See Also

- `/paper-claim-audit` — re-run after pulling Overleaf changes that touch numbers
- `/citation-audit` — re-run after pulling Overleaf changes that add/edit `\cite{...}`
- `/paper-compile` — local LaTeX build; Overleaf compiles independently in the cloud
- Overleaf Git bridge docs: https://www.overleaf.com/learn/how-to/Using_Git_and_GitHub
