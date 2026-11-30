---
name: paper-polish
description: "Polish finished prose with a second AI: a fresh editor subagent runs /paper-prose-tighten (cut only), then /paper-jargon-pass second pass (reword terms), then this skill's references/rewrite.md (active voice with \"we\", cohesion, clarity); the session that owns the text checks every edit (frozen spans byte-identical, numbers unchanged, claim unchanged) before taking it. For paper sections and for rebuttal replies (the rebuttal skill calls it with its own overlay). Use when user says \"润色\", \"过一遍措辞\", \"加强表达和衔接\", \"用 We 主动语态\", \"语言 clarity\", \"让 AI 改一下表达\", \"polish the prose\", \"improve flow\", \"active voice\", or after a section or reply is settled and should read well."
argument-hint: "[paper-dir | section .tex files | reply .md] [— overlay: <file>#<section>] [— frozen: <list or file>] [— ledger: <blind-read ledger>]"
allowed-tools: Bash(*), Read, Write, Edit, Grep, Glob, Agent, Skill, SendMessage
---

# Paper Polish: cut, reword, rewrite — by a second AI, checked by the owner

Polish: **$ARGUMENTS**

User (2026-11-12): 「我们尽量用 We 这样子的主动语态，你让 AI 给你加强下表达和衔接，以及语言的 clarity」, 「让另一个 AI 润色 … 先 paper prose tighten, 再 paper jargon pass」, 「删和改不要放一个」, 「这一套应该封装为一个单独的 skill, 这样 paper 也能用, 不只是 rebuttal」.

This skill only orchestrates. The rules live in the skills it calls and in `references/`. Read a step's file when the step starts, not before; after a context compaction, read the current step's file again before going on.

| Step | What | Done by | Rules | Read when it starts | Script |
|---|---|---|---|---|---|
| 0. Inputs | Scope, frozen spans, overlay, ledger, evidence | the owner | | [references/inputs.md](references/inputs.md) | `polish_scope.py` |
| 1. Blind read | Where does a fresh reader stall? | fresh subagents in parallel, one per share of the scope, in interactive sessions too (user 2026-11-27); skipped when the caller passes a ledger | `/paper-jargon-pass` pass 1, or the caller's blind-read file | [references/blind-read.md](references/blind-read.md) | `blind_pack.py` |
| 2. Reconcile | Do the numbers and terms the ledger touched match their sources? | the owner | `/paper-jargon-pass` second pass, 「改之前先对账」 and B 组; its 血统词 grep on the in-scope lines | the same file | |
| 3. Cut | Which sentences carry no claim? | the editor | `/paper-prose-tighten` (cut only) | owner: [references/editor-brief.md](references/editor-brief.md). Editor: `references/editor-instruction.md`, passed by path; the owner does not read it | |
| 4. Reword, then rewrite | Terms the reader stalled on; then active "we" voice, cohesion, clarity on what survived | the same editor | `/paper-jargon-pass` second pass (A 组), then [references/rewrite.md](references/rewrite.md) | the same two | |
| 5. Check | Did any edit move a frozen span, a number or a claim? | the owner | § 5 | [references/check.md](references/check.md) | `check_edits.py`, `apply_edits.py` |
| 5b. Short last lines | Which paragraphs now end in a line under half the column? | the same editor, again | § 5b | [references/short-last-lines.md](references/short-last-lines.md) | the same two |
| Report | What the user must rule on, what changed, suggested experiments | the owner | | [references/report.md](references/report.md) | |

**Roles.** The **owner** is the session that wrote the text or holds its evidence. It never does steps 1, 3, 4 or 5b itself: after days with the evidence it no longer sees its jargon, its filler, or a passive that hides who acted. The **editor** is one fresh subagent per unit (one part of a paper section, or one reply). It is not the drafter, and it is not a blind reader.

**Why this order.** Blind read first: it is the only step that cannot be repeated by someone who has seen the evidence. Cut before reword: a term in a sentence that is about to go needs no definition. Rewrite last: a sentence is rewritten once, with its terms settled and its neighbours final.

**Scripts.** The owner's mechanical work runs from `scripts/`, not from code written anew each run. Run them with `python3` by absolute path, and do not `cd` into the skill directory: it is usually a symlink, and a relative path typed from inside it resolves against the real directory. `--help` prints each one's arguments, inputs and outputs; each ends its output with the next step. All only read, except `apply_edits.py --write`. The readers and the editors are a Tier-2 static fan-out ([`fan-out-pattern.md`](../shared-references/fan-out-pattern.md)).

**Page count is not the polish's job** (user 2026-11-16「skill 里可以写明 polish 不处理页数」). The polish neither checks nor reports the page limit. Page tightening is a separate pass (`/paper-float-compact`). The rest of the rule is in `references/inputs.md`.

## 5. Check every edit (owner)

The checks, the heading limit and how the taken edits reach the real file are in [references/check.md](references/check.md).

## 5b. Short last lines (papers)

A paragraph may not end in a line shorter than half its column (a runt). The gate (how to find and clear one) and the polish's own round are in [references/short-last-lines.md](references/short-last-lines.md); that file holds the one copy of the gate.

## 6. No acceptance read

The polish ends after step 5b with the report. It sends no acceptance blind read after the edits, in any round (user 2026-11-16「polish 去掉 acceptance blind read , 一次都不做.」): step 1 is the only blind read, and the § 5 checks gate every edit. The rebuttal wording pass, which calls the polish, adds none either (user 2026-11-26「rebuttal 也去掉」).

## Report

Read [references/report.md](references/report.md) before writing it.
