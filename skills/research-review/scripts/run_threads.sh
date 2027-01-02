#!/usr/bin/env bash
# Start reviewer threads through `codex exec`, and wait for one to end. Why each flag: ../references/codex-exec.md
#
#   run_threads.sh [-m <model>] <cwd> <out dir> <effort> <prompt file>...
#       One thread per prompt file, launched 15 s apart. A thread is named after its file: logic_prompt.txt is
#       `logic`, with logic.events.jsonl, logic.stderr.log and, at the end, the reply logic.last_message.md in
#       <out dir>. Prints "<name> <thread id>" once the thread is running. Exit 1 with the reason when one did
#       not start: that one is not left running, and the files after it are not sent.
#
#   run_threads.sh wait <out dir> <name>
#       Returns when the thread ends, and prints its last event and where the reply is. Exit 1 with the reason
#       when it ended without one. Run it on the machine the thread runs on. A follow-up round is `<name>.r2`.
set -euo pipefail

START_LIMIT=45   # seconds for the model to begin answering; codex takes about 15 to give up on a refused login

die() { echo "run_threads: $*" >&2; exit 1; }
absolute() { case $1 in /*) echo "$1" ;; *) echo "$PWD/$1" ;; esac; }
# below, $1 is <out dir>/<name>
completed() { grep -q '^{"type":"turn\.completed"' "$1.events.jsonl"; }
failed() { grep -q '^{"type":"turn\.failed"' "$1.events.jsonl"; }
answering() { grep -qP '^\{"type":"item\.(?!.*"type":"error")' "$1.events.jsonl"; }
retrying() { tail -n 1 "$1.events.jsonl" | grep -q '^{"type":"error"'; }
alive() {  # by the reply file on its command line, which a follow-up round has too
  pgrep -f -- "-o $(sed 's/[][\.*^$+?(){}|]/\\&/g' <<< "$1.last_message.md") " > /dev/null
}
reason() {  # codex puts some reasons in its events, others on stderr only
  { grep -E '^\{"type":"(turn\.failed|error)"' "$1.events.jsonl" | tail -n 1 || tail -n 5 "$1.stderr.log"; } | cut -c1-600
}

if [ "${1:-}" = wait ]; then
  [ $# = 3 ] || die "usage: run_threads.sh wait <out dir> <name>"
  t=$(absolute "$2")/$3
  [ -f "$t.events.jsonl" ] || die "no $t.events.jsonl; the name is the prompt file's, without _prompt.txt"
  until completed "$t" || failed "$t" || ! alive "$t"; do sleep 5; done
  for _ in {1..20}; do alive "$t" || break; sleep 0.5; done   # let codex write the reply file and exit
  tail -n 1 "$t.events.jsonl" | cut -c1-600
  completed "$t" && [ -s "$t.last_message.md" ] || die "$3 ended without a reply: $(reason "$t")"
  echo "reply: $t.last_message.md"
  exit
fi

model=()
if [ "${1:-}" = -m ]; then model=(-m "$2"); shift 2; fi
[ $# -ge 4 ] || die "usage: run_threads.sh [-m <model>] <cwd> <out dir> <effort> <prompt file>..."
cwd=$1 out=$(absolute "$2") effort=$3
shift 3
[ -d "$cwd" ] || die "no directory $cwd"
for prompt in "$@"; do [ -s "$prompt" ] || die "no prompt in $prompt"; done
mkdir -p "$out"

launched=
for prompt in "$@"; do
  name=$(basename "$prompt" .txt)
  name=${name%_prompt}
  t=$out/$name
  ! alive "$t" || die "$name is already running in $out"
  # the children share one login, whose refresh token is single-use
  while [ -n "$launched" ] && [ $((SECONDS - launched)) -lt "${CODEX_EXEC_LAUNCH_STAGGER_SEC:-15}" ]; do sleep 1; done
  launched=$SECONDS
  rm -f "$t.last_message.md"
  setsid nohup codex exec --skip-git-repo-check --json --cd "$cwd" --sandbox read-only \
    --disable memories "${model[@]}" -c "model_reasoning_effort=\"$effort\"" -o "$t.last_message.md" - \
    < "$prompt" > "$t.events.jsonl" 2> "$t.stderr.log" &
  pid=$!
  running() { kill -0 "$pid" 2> /dev/null; }
  until answering "$t" || completed "$t" || failed "$t" || ! running || [ $((SECONDS - launched)) -ge $START_LIMIT ]; do
    sleep 1
  done
  id=$(sed -n '1s/.*"thread_id":"\([^"]*\)".*/\1/p' "$t.events.jsonl")
  if completed "$t" || { [ -n "$id" ] && running && ! failed "$t" && ! retrying "$t"; }; then
    echo "$name $id"
  else
    kill -- "-$pid" 2> /dev/null || true   # setsid made it the leader of its own process group
    die "$name did not start: ${id:-no thread id}: $(reason "$t")"
  fi
done
