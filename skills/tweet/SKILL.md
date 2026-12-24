---
name: tweet
description: "Write a post for X / Twitter about the user's own research, and the LinkedIn version when asked: one result (a leaderboard score, a new benchmark), a release of code, weights or data, or the launch thread of a paper. Use when the user says 写个推特, 发推, 推文, 能发推特的, 有啥能发推的, 写推特和 linkedin, 宣传论文, 群宣传, 'tweet this', 'write a tweet', 'announce the paper', 'post on X', or pastes the link of a post they just published. Drafts only: the user posts. Not for the project page or the film (paper-website), nor for getting a row on a board (submit-leaderboard)."
argument-hint: "[what to announce, or the link of the published post]"
allowed-tools: Bash(*), Read, Write, Edit, Grep, Glob, WebFetch
---

# Tweet

A post is one true sentence that makes the work look good, and a link. The user posts it; this skill never does.

## 1. Find the one piece of news

- **Look up what is already out**: the project's record of posts (step 5). A post says only what is new since then. After a launch, a release post names the code, weights and data and does not introduce the method again (user 2026-12-23「这些我发过了, 你就单独说我们开源了…」).
- **Asked what could be posted**, compare the candidates and recommend one, with its draft. A good one is a win that a stranger understands without a qualifier. A mid-table rank is not news; say so in one line per board.
- **Pick the kind**:

| Kind | Length | Where |
|---|---|---|
| A result, such as a leaderboard score | one sentence and one link | step 2 |
| A release of code, weights or data | what is out, one line on what is in it, one link per item | step 2 |
| First announcement of a paper | a thread of 3–5 posts with the video or Figure 1 | `references/launch-thread.md` |
| Chinese message for research groups | one message | `references/group-post-zh.md` |

## 2. Write it

**A result post is one sentence.** Shape:

```
<System> scores <number> on <Benchmark>, <what the benchmark tests, in half a clause>: higher than <the rows it beats, counted> on <the official leaderboard>.
<paper link>
```

The user cut a draft of this kind to exactly that. What went: how the method works, what it runs on, and that the run was our own on the same protocol. The link's card already shows the paper's title. So before handing over, delete every sentence after the first and put one back only if the news is unreadable without it. No emoji, hashtag or 🧵 on a result post.

**More results of the same paper** go out as replies under the first result post, one sentence each and without the link, which the first post already carries (how the user posted them). Draft each so that it also reads on its own.

**Only strengths** (user 2026-12-23「推文也不应该写劣势」). No limitation, no loss, no rival that scores higher, no "but". Choose a scope in which the win is true and name that scope in the sentence.

**Every word true.** Leaving a weakness out is a choice of scope; a false scope is an error:

- Each number traces to the paper's table or the result file, with the same baseline, benchmark and unit. A difference between two rates is "points", not "%". Do not round in the flattering direction.
- Read a board on the day of the draft, from its data, and count the rows. "Higher than all N <kind> on the leaderboard" needs all N rows of that kind to be lower. "First", "best", "SOTA" and "tops the leaderboard" need every row to be lower.
- "Ranks" or "is on the leaderboard" needs our row to be there. Before that, write "scores X, higher than …".
- "Open source" or "released" needs a page that opens for someone who is not logged in.
- Asked for a punchier claim than the evidence supports, write the strongest version it does support and say outside the post which word could not be used.

**Leave out**:

- how the method works: block sizes, losses, training recipe, ablations;
- anything the project's notes mark as not public: an unreleased system or its name, a paper under review and its venue, hardware;
- @handles the user did not give, and fake likes, reposts or screenshots of a post.

**LinkedIn**, only when asked for: the same news and the same rules, a few sentences longer, in plain words for readers outside the field.

## 3. Check

- **Length**: `python3 scripts/count_posts.py <file>` (this skill's folder). The limit is 280 weighted characters: a URL is 23, an emoji or a CJK character is 2. Fix every post marked OVER.
- **Links**: open each one without logging in. A release post waits until the upload is complete.
- **Card**: `curl -sL <link> | grep -iE 'og:title|twitter:card'`. A page without these tags shows as a bare link; prefer the one that has them (arXiv, GitHub and Hugging Face do).

## 4. Hand over

Paste the post in the reply as plain text, with no blockquote (user 2026-12-22「你不要 引用不然不好复制」). Under it, at most three short lines: whether it can go out now, what would make it false later (a new row, a new count), and the scope chosen when a row above us was left out, so that a reply asking about it is no surprise. For a launch, add the video or figure with its path, duration and size.

**When the user pastes back an edited draft**, their wording is the new baseline: keep it, fix only typos and grammar, count the length again, and check any number or scope they changed.

## 5. After it is posted

When the user sends the link:

1. Read the live text. `https://api.fxtwitter.com/2/conversation/<id>` returns the post and the replies under it as JSON; send only the id. The link may be the first post's even when the news is in the replies. X's own embed addresses may refuse a server.
2. Compare it with the draft. Check that what is live is true; if a number or link is wrong, tell the user at once.
3. Add a line to the project's record of posts: date, link, the news, the final text. Keep the record in the project's notes on promotion, not here.
4. A cut or rewording the user has made is a rule for the next draft. If it is not in step 2 yet, add it there in general terms.
