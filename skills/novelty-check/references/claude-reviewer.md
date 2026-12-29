# The Claude reviewer, for an idea a Codex session wrote

Put the Phase C prompt in a file and send it to Claude Code, from an empty
directory, so that the reviewer loads no project notes; the paths are absolute:

```bash
(cd "$(mktemp -d)" && claude -p --setting-sources project --strict-mcp-config --mcp-config '{"mcpServers":{}}' \
  --disable-slash-commands --tools 'Read,WebSearch,WebFetch' --allowedTools 'Read WebSearch WebFetch' \
  --effort xhigh --output-format stream-json --verbose \
  "$(cat <prompt file>)" < /dev/null > <reply>.jsonl 2> <reply>.stderr.log)
```

Without `--setting-sources project` a non-interactive run can hang before its
first event. `--disable-slash-commands` keeps the reviewer from loading skills.
Add `--model` only when the invocation names one.

When it exits, write the reply to a file and print how the run ended, the
session id and the model:

```bash
python3 -c 'import json,sys
events = [json.loads(line) for line in open(sys.argv[1]) if line.strip()]
last = events[-1]
open(sys.argv[2], "w").write(last["result"])
print("error" if last["is_error"] else "ok", last["session_id"], *dict.fromkeys(e["message"]["model"] for e in events if e["type"] == "assistant"))
print(*[e for e in events if e.get("subtype") == "model_refusal_fallback"])' <reply>.jsonl <reply>.md
```

Two models, or a `model_refusal_fallback` line, mean that a second model took
over: record the one that answered. `error`, or a last line with no `result`,
means that the review did not run; the reply or `<reply>.stderr.log` says why.

If `claude` is not logged in on this host, is at its usage limit, or the rules of
the project or the host keep its login off limits, run the same command on a host
where it may be used.

Trace with the command of *Review Tracing* in `SKILL.md`, these arguments in place of its own:

```
--backend claude-code --tool "claude -p" --executor codex --executor-model <the Codex model that wrote the idea> \
--thread-id <session id> --reported-reviewer-model <the model that answered>
```
