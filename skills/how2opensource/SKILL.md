---
name: how2opensource
description: "Make a finished paper, or its code, data or weights, public: put its project page on a public URL, build the arXiv source package from the submitted version, fill in arXiv's submission form, and release code, datasets or weights with as little text as possible. Use when the user says 开源, 传 HF, 上传 hf, 更新数据集, 公开数据集, 放权重, release the code, 'upload to Hugging Face', adds files to a repo that is already public, or when the user says arxiv 怎么放, 上 arXiv, 挂 arXiv, 放 arxiv, arXiv 包, 打包源码, 网站发个公开的, 项目页公开, 放到 pdf 里, how2opensource, 'post to arXiv', 'make the project page public', 'build the arXiv tarball', or pastes an arXiv upload error such as 'file not found: figures/x.pdf'. Not for building the page or the promo film (paper-website), not for searching or downloading papers (arxiv)."
argument-hint: "[paper tex repo] [— ref: <frozen tag>] [— page: <project page html>]"
allowed-tools: Bash(*), Read, Write, Edit, Grep, Glob
---

# how2opensource: make a paper, code, data or weights public

Working on: **$ARGUMENTS**

## Public text: as little as possible

Every public file other than the paper and its project page (README, dataset or model card, repo
description, metadata, code comments) says only what a stranger needs to use it, in as few words as
will do (user 2026-12-18「opensource 的 少写文字」「写得越少越好」):

- A README or card is one sentence on what it is, then the files or the one command to use it. No
  background, method, motivation, caveats, limitations, how it was made, or plans.
- What a user of it must do or watch for (which field to feed the model, a failure that looks like a right answer) is
  usage, not a caveat: put it in the README, or in a `FAQ.md` when there are several, not in a message for the user to
  forward (user 2026-12-28「你直接写到 readme 把」).
- Metadata records keep only the fields a user reads (id, what it shows, the label, the file); the
  bookkeeping fields used to build them stay home.
- Nothing internal: machine names, local paths, hardware, run or checkpoint names, dates, notes on
  what does not work.
- When unsure whether a sentence is needed, delete it.

## Every release

- Public is outward-facing: only when the user asked for it, and under the account the user names
  (`gh api user --jq .login` says which one is active). Data and weights go to Hugging Face, code to GitHub.
- Releasing a dataset, videos or weights: read [references/releasing-data.md](references/releasing-data.md) first.
- **Privacy scan** of the directory that goes out, before every upload:

  ```bash
  python3 "${ARIS_REPO:-$(cat ~/.aris/repo)}/tools/privacy_check.py" --tree <dir> \
    --leak '<hardware|run names|recipe names|collaborators|words that describe unpublished work>' --allow '<public names>'
  ```

  It reads file names, text files with their comments, video container tags and JPEG metadata, prints every match, and
  lists the files it could not read. Home paths are covered already, and so are the machine names in this checkout's
  private list (it warns when there is none). `--allow` takes the public names it may hit, such as the paper's own, its
  benchmarks' and, once the paper is public, its authors'; never filter the output instead.
- **Before the first upload**, write one line per source of what goes out (our code, the base model, simulator assets, a
  closed model's outputs, a collaborator's data or key, a patent draft): its terms, and the licence they leave us. Data
  made from a closed model's outputs is the user's call: say what that model's terms forbid and ask before uploading it.
- **Code goes public after one check**: in an empty directory, on a machine without our environments, install it from
  the README and run the shortest inference command. Releases break there (an unpinned Python or package, a missing
  dependency or weight file), and passing tests do not show it. Then publish
  (user 2026-12-22「你为啥跑这么多 你把开源开源了不就行了吗」). The other README commands (a training step, the scoring that
  gives the paper's numbers, each further benchmark) run afterwards, each cut to minutes by its own limit flags; fix a
  break in the public repo, and tell the user which commands have not run.
- **After each release, in the same turn**: link it from the code README and the project page, and point the old links at
  it. Once the paper is on arXiv, the same BibTeX goes into the README, every model and dataset card, and the page.

## Publishing a paper

Read [references/publishing-a-paper.md](references/publishing-a-paper.md) first, before any of these; its steps are not
repeated here:

- the project page goes on a public URL, or its link goes into the PDF;
- the arXiv source package is built or uploaded, for a first or a later version, or arXiv rejects it
  ("file not found: figures/x.pdf");
- arXiv's submission form is filled in, or the paper has just been announced.

The default is the submitted version, unchanged; what else goes in, and posting it, is the user's decision.
