# Reviewer threads through `codex exec`

These are the arguments the MCP bridge builds (`mcp-servers/codex-exec/server.py`,
`build_argv`), with memories off; `../scripts/run_threads.sh` holds the launch. They
name no model: Codex runs the host's configured default
(`../../shared-references/reviewer-routing.md`); add `-m <model>` (the script's
first argument) only when the invocation names one. `<effort>` is the one in the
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
S=<this skill's dir>/scripts/run_threads.sh
C=<the manuscript's directory, or its copy>; P=<prompt dir>; T=<trace dir>   # PDF-only mode: C = P = the review directory
bash $S "$C" "$T" <effort> "$P/logic_prompt.txt" "$P/structure_prompt.txt"   # an idea or project: logic only
```

It launches the threads 15 s apart, prints `<name> <thread id>` for each once the
model is answering, and writes `<name>.events.jsonl`, `.stderr.log` and
`.last_message.md` (the reply) in `$T`. It exits 1 with the reason when a thread
did not start; the ones after it were not sent. Then wait for each thread in its
own background call (Bash `run_in_background`), on the same host:

```bash
bash $S wait "$T" logic
```

It returns when the thread ends, and exits 1 with the reason when there is no reply.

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

Wait for it as in Round 1, under the name `$k.r2`. Record `tool: codex exec`
or `codex exec resume` in the trace (`save_trace.sh --tool`).
