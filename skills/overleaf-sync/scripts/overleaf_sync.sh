#!/usr/bin/env bash
# Sync Overleaf clones that ARE the paper (the shared-clone layout in SKILL.md): fetch, rebase, push.
# usage: overleaf_sync.sh [--check] <clone>...
#        overleaf_sync.sh --clone <project id> <new directory>
#   --check   fetch, then print where the clone stands against Overleaf; changes no file, commit or remote
#   --clone   make a clone with the same token, then print what --check prints
#
# Syncs only: it never adds or commits. The clone is a shared working tree that often holds other
# sessions' regenerated tables and figures, and only the author of a change knows which files are theirs:
#   git -C <clone> commit -m "what changed" -- sec/3_method.tex && overleaf_sync.sh <clone>
# A staged but uncommitted change makes it stop: the rebase would autostash it away, the remote would not
# change, and the run would still look like a sync. Unstaged changes are autostashed and put back, so a
# locally compiled PDF is never pushed.
#
# Local commits keep their shas while Overleaf has nothing new. When it has, they are rebased onto it; if
# one of them is a merge commit, Overleaf's side is merged in instead, because a rebase drops merge commits
# together with any edit made inside one.
#
# Auth: OVERLEAF_TOKEN_FILE names a file holding the git token; git reads it through a credential helper, so
# the token is on no command line. Unset, git's own credential helper answers. A token that `git clone
# https://git:<token>@...` left in the clone's config is removed once a fetch has worked without it. The
# project id is the clone's directory name if it is 24 hex digits, else the last part of its origin URL.
#
# One run per clone at a time, across machines: .git/overleaf-sync.lock is created exclusively (flock does
# not exclude an NFS client from a process on the server).
#
# A push is confirmed by fetching the remote again and comparing trees, never by push's exit code: Overleaf
# can accept a push whose reply never arrives. A failure prints how long the clone has gone without a
# confirmed sync.
set -euo pipefail

usage() { sed -n '3,6p' "$0" >&2; exit 2; }
check=0 new='' clones=()
if [ "${1:-}" = --clone ]; then [ $# -eq 3 ] || usage; new="$2"; shift 2; fi
for a in "$@"; do
  case "$a" in
    --check) check=1 ;;     # before or after the clone
    "" | -*) usage ;;       # an unknown option must not turn into a sync
    *) clones+=("$a") ;;
  esac
done
[ "${#clones[@]}" -gt 0 ] || usage
set -- "${clones[@]}"
[[ -z "$new" || "$new" =~ ^[0-9a-f]{24}$ ]] || { echo "not a project id (24 hex digits, the last part of the project's web address): $new" >&2; exit 2; }

if [ -n "${OVERLEAF_TOKEN_FILE:-}" ]; then
  [ -s "$OVERLEAF_TOKEN_FILE" ] || { echo "OVERLEAF_TOKEN_FILE is empty or missing: $OVERLEAF_TOKEN_FILE" >&2; exit 1; }
  OVERLEAF_TOKEN_FILE="$(realpath "$OVERLEAF_TOKEN_FILE")"
  export OVERLEAF_TOKEN_FILE
fi
export GIT_TERMINAL_PROMPT=0            # a missing credential is an error, not a hung prompt
REMOTE=refs/remotes/origin/main
LOCK=.git/overleaf-sync.lock
LOCK_WAIT="${OVERLEAF_LOCK_WAIT:-300}"  # seconds to wait for another run
LOCK_STALE=1500                         # no run lasts this long: at most three network calls of 300 s

net_git() {  # a git command that talks to Overleaf
  if [ -n "${OVERLEAF_TOKEN_FILE:-}" ]; then
    # shellcheck disable=SC2016  # expanded by the shell git starts for the helper
    timeout 300 git -c credential.helper= -c 'credential.helper=!f() { [ "$1" = get ] && printf "username=git\npassword=%s\n" "$(tr -d "\r\n" < "$OVERLEAF_TOKEN_FILE")"; }; f' "$@"
  else
    timeout 300 git "$@"
  fi
}

talk() {  # net_git; shows what git said, and what to do about a refusal that git's words do not explain
  local said rc=0
  said="$(net_git "$@" 2>&1)" || rc=$?
  [ -z "$said" ] || printf '%s\n' "$said" >&2
  [ "$rc" -ne 0 ] || return 0
  case "$said" in
    *"Enter your Git authentication token"* | *"Authentication failed"*)
      echo "  Overleaf does not accept this token: the user has to put a new one in the token file, not in chat" ;;
    *"error: forbidden"*)
      echo "  we hold reviewer rights only: nothing can be pushed until the project's owner shares edit access" ;;
    *"error: 403"*)
      echo "  the token was accepted and this project refused it: a new token will not help, ask the user for another project id to try" ;;
  esac >&2
  return "$rc"
}

fetch() { talk fetch -q "https://git.overleaf.com/$id" "+refs/heads/main:$REMOTE"; }

keys_with_token() {  # config keys of this clone whose Overleaf URL carries a credential; never the value
  { git config --local --get-regexp '^(remote|branch)\.' || true; } \
    | sed -nE 's#^([^ ]+) https?://[^/ ]*@git\.overleaf\.com/.*#\1#p' | sort -u
}

drop_token() {  # only after a fetch that did not use it
  local key
  for key in $(keys_with_token); do
    git config --local --replace-all "$key" "https://git.overleaf.com/$id" '^https?://[^/]*@git\.overleaf\.com/'
    echo "removed the token from this clone's $key (this run authenticates without it)"
  done
}

last_sync() {
  local last
  last="$(cat .git/last-overleaf-sync 2>/dev/null || true)"
  if [ -n "$last" ]; then
    echo "last confirmed sync $(( ($(date +%s) - last) / 3600 )) h ago ($(date -d "@$last" '+%Y-%m-%d %H:%M'))"
  else
    echo "no confirmed sync recorded"
  fi
}

not_synced() {  # $1 = the step that failed
  printf '\n  ## OVERLEAF NOT SYNCED: %s\n  ## failed at: %s\n  ## %s; until one is confirmed the web editor may show the old draft\n\n' \
    "$id" "$1" "$(last_sync)" >&2
}

token_help() {
  [ -n "${OVERLEAF_TOKEN_FILE:-}" ] || cat >&2 <<'HELP'
  OVERLEAF_TOKEN_FILE is not set, so git's credential helper was asked. Put the Overleaf git token in a file
  only you can read and set OVERLEAF_TOKEN_FILE to it, or store it in the helper (tools/overleaf_setup.sh).
HELP
}

fetch_help() {
  token_help
  [ -z "${OVERLEAF_TOKEN_FILE:-}" ] && [ -n "$(keys_with_token)" ] || return 0
  cat >&2 <<'HELP'
  This clone's config still holds a token. It may be the only copy, so it stays. To move it into a file:
    (umask 077; git -C <clone> remote get-url origin | sed -E 's#^https?://([^:/@]*:)?([^@/]*)@.*#\2#' > <file>)
HELP
}

take_lock() {
  local me=$BASHPID start=$SECONDS host pid born denied=0
  until (set -o noclobber; echo "$HOSTNAME $me" > "$LOCK") 2>/dev/null; do
    if ! born="$(stat -c %Y "$LOCK" 2>/dev/null)"; then  # released just now, or the directory is not writable
      denied=$((denied + 1))
      [ "$denied" -lt 5 ] || { echo "cannot create $PWD/$LOCK" >&2; return 1; }
      sleep 0.2; continue
    fi
    host="" pid=""
    read -r host pid < "$LOCK" 2>/dev/null || true
    if { [ "$host" = "$HOSTNAME" ] && [ -n "$pid" ] && ! kill -0 "$pid" 2>/dev/null; } \
        || [ $(($(date +%s) - born)) -gt "$LOCK_STALE" ]; then
      mv "$LOCK" "$LOCK.$HOSTNAME.$me" 2>/dev/null && rm -f "$LOCK.$HOSTNAME.$me"  # its owner died
      continue
    fi
    if [ $((SECONDS - start)) -ge "$LOCK_WAIT" ]; then
      echo "another sync of this clone is running: ${host:-unknown host} pid ${pid:-unknown}" >&2
      return 1
    fi
    sleep 1
  done
  trap 'rm -f "$LOCK"' EXIT
}

halfway() {  # what must be resolved by hand before anything else; empty if nothing
  local files
  if [ -d .git/rebase-merge ] || [ -d .git/rebase-apply ]; then
    echo "a rebase stopped halfway"
  elif [ -f .git/MERGE_HEAD ]; then
    echo "a merge stopped halfway"
  else
    files="$(git diff --name-only --diff-filter=U | tr '\n' ' ')"
    [ -z "$files" ] || echo "unresolved conflict in ${files% }"
  fi
}

halfway_help() {  # $1 = what halfway printed
  case "$1" in
    unresolved*) cat <<'HELP'
  Uncommitted edits here clash with web edits that a sync pulled in. In the file, "Updated upstream" is Overleaf's
  text and "Stashed changes" the uncommitted one (`git stash list` still has it). Before resolving, find whose it
  is: another session's text, or an old version that was never committed, so co-authors have never seen it.
  After that, `git restore --staged <file>` clears the conflict mark; the next sync stops until it is gone.
HELP
    ;;
    *) echo "  It belongs to the session whose sync stopped there. Unless that is you, do not continue or abort it." ;;
  esac
}

show_state() {
  local state fetched=0 name email key
  if fetch; then fetched=1; else fetch_help; fi
  echo "HEAD         $(git log -1 --format='%H %<(80,trunc)%s')"
  if [ "$fetched" = 1 ]; then
    echo "Overleaf     $(git log -1 --format='%H %<(80,trunc)%s' "$REMOTE")"
    if git diff --quiet "$REMOTE" HEAD; then echo "trees        equal"; else echo "trees        differ"; fi
    echo "to push      $(git rev-list --count "$REMOTE"..HEAD) commits"
    echo "to pull      $(git rev-list --count HEAD.."$REMOTE") commits"
  else
    echo "Overleaf     NOT READ: the fetch failed"
  fi
  state="$(halfway)"; echo "halfway      ${state:-nothing}"
  [ -z "$state" ] || halfway_help "$state"
  state="$(git diff --cached --name-only | tr '\n' ' ')"; echo "staged       ${state:-nothing}"
  state="$(git diff --name-only | tr '\n' ' ')"; echo "not staged   ${state:-nothing}"
  state="$(git ls-files --others --exclude-standard | tr '\n' ' ')"; echo "untracked    ${state:-nothing}"
  name="$(git config --local user.name || true)" email="$(git config --local user.email || true)"
  if [ -n "$name" ] && [ -n "$email" ]; then
    echo "identity     $name <$email>"
  else
    echo "identity     NOT SET in this clone; commits would use: $(git config user.name || echo nobody) <$(git config user.email || true)>"
  fi
  for key in $(keys_with_token); do echo "token        in this clone's $key; the next sync removes it"; done
  echo "synced       $(last_sync)"
  [ "$fetched" = 1 ]
}

sync() {
  local stuck
  stuck="$(halfway)"
  if [ -n "$stuck" ]; then
    echo "$stuck in $PWD" >&2; halfway_help "$stuck" >&2; not_synced "$stuck"; return 1
  fi
  if ! git diff --cached --quiet; then
    echo "staged but uncommitted changes in $PWD; this script does not commit:" >&2
    git diff --cached --stat >&2
    return 1
  fi
  fetch || { fetch_help; not_synced "fetch"; return 1; }
  drop_token
  if ! git merge-base --is-ancestor "$REMOTE" HEAD; then
    # a conflict needs a person: the clone stays halfway, unstaged changes wait in the autostash
    if [ -n "$(git rev-list --merges "$REMOTE"..HEAD)" ]; then
      git merge --autostash --no-edit "$REMOTE" || { not_synced "merge (conflict with web edits; resolve by hand)"; return 1; }
    else
      git -c rebase.autoStash=true rebase "$REMOTE" || { not_synced "rebase (conflict with web edits; resolve by hand)"; return 1; }
    fi
  fi
  if ! git diff --quiet "$REMOTE" HEAD; then
    talk push "https://git.overleaf.com/$id" HEAD:refs/heads/main || true
    fetch || { not_synced "fetch after the push: it may have landed; run the sync again, never force"; return 1; }
    git diff --quiet "$REMOTE" HEAD || { not_synced "push (remote tree differs from HEAD after pushing; after an edit on the web meanwhile, run the sync again; never force)"; return 1; }
  fi
  date +%s > .git/last-overleaf-sync
  echo "==> remote tree equals HEAD $(git rev-parse HEAD)"
  if [ "$(git rev-parse "$REMOTE")" != "$(git rev-parse HEAD)" ]; then
    echo "    as Overleaf's own commit $(git rev-parse "$REMOTE")"
  fi
  stuck="$(halfway)"
  if [ -n "$stuck" ]; then echo "WARN: $stuck" >&2; halfway_help "$stuck" >&2; fi
}

if [ -n "$new" ]; then
  talk clone -q "https://git.overleaf.com/$new" "$1" || { token_help; echo "not cloned: $new" >&2; exit 1; }
  check=1
fi

failed=0
for clone in "$@"; do
  (
    cd "$clone" || exit 1
    id="$(basename "$PWD")"
    [[ "$id" =~ ^[0-9a-f]{24}$ ]] || id="$(git remote get-url origin | sed 's|.*/||; s|\.git$||')"
    echo "==== $id"
    take_lock || { [ "$check" = 1 ] || not_synced "waiting for the lock"; exit 1; }
    if [ "$check" = 1 ]; then show_state; else sync; fi
  ) || failed=1
done
if [ "$failed" = 1 ]; then
  [ "$check" = 1 ] || echo "at least one clone did not sync; see above" >&2
  exit 1
fi
