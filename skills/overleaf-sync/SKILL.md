---
name: overleaf-sync
description: "Two-way sync between a local paper directory and an Overleaf project, so ARIS audit/edit workflows stay on the local copy while collaborators edit in the Overleaf web UI. Use when user says \"同步 overleaf\", \"更新 overleaf\", \"overleaf sync\", \"推送到 overleaf\", \"connect overleaf\", \"Overleaf 桥接\", \"pull overleaf\", \"push overleaf\", or wants to bridge their ARIS paper directory with an Overleaf project, and before committing in a paper directory that is an Overleaf clone."
argument-hint: "[<clone>... | setup <project-id> | pull | push | status]"
allowed-tools: Bash(*), Read, Grep, Glob, Edit, Write, Skill
---

# Overleaf Sync

Keep an Overleaf clone in step with its project over the Overleaf Git bridge. When the clone itself is the
paper directory, follow this page. For a separate `paper/` kept in step with `paper-overleaf/` by rsync (the
`setup`, `pull`, `push` and `status` sub-commands), and for storing the token in the OS keychain the first
time, read `references/mirror-layout.md`. Never print the token or ask the user to paste one into chat.

## Shared-clone layout: the clone is the paper

Several sessions write into one clone, so nobody commits or pushes work that is not theirs.

```bash
S="${CLAUDE_SKILL_DIR:-$ARIS_REPO/skills/overleaf-sync}/scripts/overleaf_sync.sh"
export OVERLEAF_TOKEN_FILE=<token file>     # the path is in the project's memory; unset: git's credential helper
bash "$S" --check <clone>                   # before editing: fetches and prints, changes nothing
git -C <clone> commit -m "<what changed>" -- <your files>
bash "$S" <clone>                           # rebase onto the web edits, push, confirm
```

- `--check` prints both heads and how many commits each side lacks, what is staged, not staged or untracked,
  a rebase or merge stopped halfway, the commit identity and the last sync. That is all the state there is:
  no token command, `ls-remote` or process search of your own.
- The sync ends with `==> remote tree equals HEAD <sha>`. That line is the check on the remote; do not
  compare again. `OVERLEAF NOT SYNCED` names the step that failed.
- One run per clone at a time: a second one waits. A sync stops while something is staged, and removes a
  token that `git clone https://git:<token>@...` left in the clone's config.

Rules:

- **Commit your own files by path, then sync at once, without asking** (user 2026-08-24; 2026-11-10「推. 记住
  以后都自动推」), and give the pushed sha in the reply. `git add` a new file first; never `add -A`: the
  clone often holds figures and tables another session regenerated and its work in progress. This covers
  the clone only; a project repository still pushes when its own rules say.
- **The bibliography is the user's.** No commit of yours touches its files (`citation-audit`, "Bibliography
  is read-only").
- **The clone holds the manuscript only** (user 2026-08-01): `.tex`, `figures/`, `tables/` and the
  bibliography files. Work products (review logs and state JSON, claim-audit reports, rendered HTML, scratch
  scripts, build output) live outside it. Before a skill that writes products (`/auto-review-loop`,
  `/paper-claim-audit`, `/citation-audit`, `/render-html`), check that the working directory is not the
  clone; `.gitignore` is a backstop, not a permission. A work product committed by mistake is removed by
  path (`git commit -- <paths>`), never in a sweep that takes other sessions' work with it.
- **Build and figure scripts never push** (user 2026-07-30「不sync了他坏了」; do not add it back). Pushing is a
  step of its own; while Overleaf times out, commit in the clone and push later.
- **A new clone** goes under the paper folder of the repository the paper belongs to, listed in that
  repository's `.gitignore`; a paper that belongs to no repository goes beside the repositories, not into
  one. Set `user.name` and `user.email` in the clone's own config (`--check` says when they are missing): a
  machine's global identity may be someone else's. Pushed history is not rewritten.
- **A clone stopped halfway belongs to the session that was syncing.** Never `rebase --continue` for it; if
  your file rode into its step, `git restore --staged <your files>`.
- **After an autostash conflict** (the sync's `WARN: unresolved conflict in ...`) the file carries
  `<<<<<<< Updated upstream`. Before resolving, find whose change the work-tree side is: another session's
  uncommitted text, or a version finished long ago and never committed, which co-authors have therefore
  never seen.
- **A push reported as failed may have landed** as Overleaf's own `Update on Overleaf.` commit. Run the sync
  again: it compares trees and realigns the clone. Never force, and never "fix" the remote.
- **A 403 is the project, not the token.** When the fetch fails, git's message says which. "Enter your Git
  authentication token" is a dead token. `error: 403` without it means the token was accepted and the
  project refused it (2026-08-10, on a new project), so a new token will not help: ask the user for another
  project id to try before blaming the token or the plan. `remote: error: forbidden` on a push means we hold
  reviewer rights only, until the owner shares edit access again.
