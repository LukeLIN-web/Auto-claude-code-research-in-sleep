# Reviewer threads through `codex exec`

These are the arguments the MCP bridge builds (`mcp-servers/codex-exec/server.py`,
`build_argv`), with memories off. They name no model: Codex runs
the host's configured default (`../../shared-references/reviewer-routing.md`);
add `-m <model>` only when the invocation names one. `<effort>` is the one in the
skill's *Constants*. Each thread's prompt file goes on stdin whole, so it has no
length limit and needs no quoting. The reviewer can search the web without a flag.
`--disable memories` keeps Codex's saved memories, which can hold notes on the
user's own projects, away from the reviewer.

Keep these flags as written even when stderr calls `-c` deprecated: `--effort`
and `--no-read-memories` need codex-cli 0.180, and another host may run an older one.

**Usage limit.** When a call ends on the account's usage limit, run the same
command on another host whose Codex account has quota left; do not wait for the
reset. If there is none, save the trace with
`--status error --verdict REVIEW_UNAVAILABLE`, say in the report that the review
did not run, and do not look for a substitute model (`reviewer-routing.md`).

## Round 1

```bash
C=<the manuscript's directory, or its copy>; P=<prompt dir>; T=<trace dir>   # PDF-only mode: C = P = the review directory
for k in logic structure; do       # an idea or project: logic only
  setsid nohup codex exec --skip-git-repo-check --json --cd "$C" --sandbox read-only \
    --disable memories -c 'model_reasoning_effort="<effort>"' -o "$T/$k.last_message.md" - \
    < "$P/${k}_prompt.txt" > "$T/$k.events.jsonl" 2> "$T/$k.stderr.log" &
  sleep 15                         # the two children share one single-use refresh token
done
```

The thread id is `thread_id` on the first line of `$k.events.jsonl`. Wait for a
thread in the background (Bash `run_in_background`), with the same `$T` and `$k`:

```bash
until grep -qE '^\{"type":"turn\.(completed|failed)"' "$T/$k.events.jsonl" || ! pgrep -f "$T/$k.last_message.md" >/dev/null; do sleep 30; done; tail -1 "$T/$k.events.jsonl"
```

It ends on `turn.completed` (the reply is `$k.last_message.md`), on `turn.failed`,
or when codex exits without either; for the last two, `$k.stderr.log` says why.
An `error` event alone is not the end: the turn can recover from it.

## Follow-up rounds

Resume each thread from the cwd it was created with. `resume` takes no `--cd` or
`--sandbox` and does not keep the effort (or a named model), so pass it again,
with `--disable memories`:

```bash
cd "$C" && setsid nohup codex exec resume <thread_id> --skip-git-repo-check --json \
  --disable memories -c 'sandbox_mode="read-only"' -c 'model_reasoning_effort="<effort>"' \
  -o "$T/$k.r2.last_message.md" - < "$P/${k}_prompt_round2.txt" \
  > "$T/$k.r2.events.jsonl" 2> "$T/$k.r2.stderr.log" &
```

Wait for it as in Round 1, with the `$k.r2.` file names. Record `tool: codex exec`
or `codex exec resume` in the trace (`save_trace.sh --tool`).
