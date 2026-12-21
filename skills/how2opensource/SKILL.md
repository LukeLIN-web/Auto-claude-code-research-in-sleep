---
name: how2opensource
description: "Make a finished paper, or its code, data or weights, public: put its project page on a public URL, build the arXiv source package from the submitted version, fill in arXiv's submission form, and release code, datasets or weights with as little text as possible. Use when the user says 开源, 传 HF, 公开数据集, 放权重, release the code, 'upload to Hugging Face', or when the user says arxiv 怎么放, 上 arXiv, 挂 arXiv, 放 arxiv, arXiv 包, 打包源码, 网站发个公开的, 项目页公开, 放到 pdf 里, how2opensource, 'post to arXiv', 'make the project page public', 'build the arXiv tarball', or pastes an arXiv upload error such as 'file not found: figures/x.pdf'. Not for building the page or the promo film (paper-website), not for searching or downloading papers (arxiv)."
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
  python3 "${CLAUDE_SKILL_DIR:-$ARIS_REPO/skills/how2opensource}/../../tools/privacy_check.py" \
    --tree <dir> --leak '<machine names|hardware|run names|internal words>'
  ```

  It reads file names, text files with their comments, video container tags and JPEG metadata, and lists the files
  it could not read.
- Code is ready when every README command has run in a fresh clone of the released tree (inference, a training step,
  the scoring that turns a checkpoint into the paper's numbers), each cut to minutes by its own limit flags. Passing
  tests do not show this: no test imports a file that was left out.

## Publishing a paper

For a paper there are three deliverables, in this order, because each later one points at the earlier one:

1. the project page on a public URL;
2. `arxiv.tar.gz`, the paper's TeX source with the page linked under the authors, plus the PDF arXiv should produce;
3. the text for every field of arXiv's submission form.

Posting is the user's decision, and so is what goes in. The default is **the version that was
submitted, unchanged**: results hidden from the submission (for a venue's supplementary rules, or
because they were not ready) stay hidden unless the user says otherwise, since anything extra on
arXiv shows in a diff against the reviewed version. The arXiv-only changes are the front matter
(names instead of "Anonymous", affiliations, the page link) and the preprint mode of the style file.
Ask before printing emails; drop them if the user does.

## Step 1: put the project page on a public URL

The page itself is built by `paper-website`; this step only publishes it.

- **Host it where the authors' other pages are.** List their repos that serve GitHub Pages
  (`gh api --paginate 'user/repos?per_page=100' --jq '.[] | select(.has_pages) | .full_name'`) and
  copy the pattern, for example `<owner>/<short-name>-website` served at
  `https://<owner>.github.io/<short-name>-website/`.
- **The project repo keeps the source.** The Pages repo is a copy of the page and its assets
  (`index.html`, `fig/`, `media/`) plus an empty `.nojekyll`. Record the public URL where the project
  lists its pages, with how to update it (copy, commit, push; Pages rebuilds by itself).
- **Before it goes public**:
  - `<title>` is the paper's title, not an internal page name;
  - the privacy scan above passes on the copy, with the project's script names in `--leak`; fix a hit in the page
    source, then copy again;
  - every `src`/`href` into `fig/` and `media/` resolves to a file in the copy.
- **Publish**:
  ```bash
  gh api user/repos -f name=<repo> -F private=false -f description="Project page for <title>" -f homepage=<url>
  git push -u origin main
  gh api repos/<owner>/<repo>/pages -X POST --input - <<<'{"source":{"branch":"main","path":"/"}}'
  ```
- **Verify**: `gh api repos/<owner>/<repo>/pages --jq .status` says `built`; every asset URL returns
  200; the served `index.html` is byte-identical to the committed one.

## Step 2: the front-matter file

One file in the paper repo holds everything the arXiv version adds before the abstract; the build
puts it in place of the template's `\author{...}` group:

```latex
\author{First Author$^{1*}$ \quad Second Author$^{2*}$ \quad Third Author$^{1}$\\[2pt]
$^{1}$University One \quad $^{2}$University Two\\[4pt]
{\normalsize Project page: \url{https://<owner>.github.io/<repo>/}}
}
\AddToHook{env/abstract/before}{{\renewcommand\thefootnote{$*$}\footnotetext{Equal contribution.}}}
```

- **The page link goes on its own line under the affiliations**, above any teaser figure, as above.
- **Equal contribution is a footnote, not a line in the author block.** When the title block is
  wrapped in `\twocolumn[...]` (a teaser figure under the title), a `\thanks{}` footnote inside it is
  silently lost: the mark prints, the text does not. Emit the footnote text from the preamble
  instead, at the start of the abstract, as the `\AddToHook` line does; it lands at the foot of the
  first column on page 1. Render page 1 and look.
- Templates whose authors sit inside the document (`\icmlauthorlist`) have no `\author{}` group to
  replace: change those lines with `--swap` instead.

## Step 3: build the package

`scripts/make_arxiv.py` builds it from a git ref of the paper repo, never the working tree, and never
writes to the repo:

```bash
python3 scripts/make_arxiv.py <tex repo> <build dir> --ref <frozen tag> --out <dir> --name <paper>-arxiv \
  --swap '<review-mode line>' '<preprint-mode line>' --front-matter <front-matter file> \
  --notes <annotation macros> --leak '<internal paths|machine names|internal words>'
```

`--swap` replaces exactly one occurrence in `main.tex` (repeatable). Review mode to preprint mode:

| Style | Review | arXiv |
|---|---|---|
| CVPR-family author kits | `\usepackage[review]{cvpr}` | `\usepackage[pagenumbers]{cvpr}` |
| NeurIPS | `\usepackage{neurips_20XX}` | `\usepackage[preprint]{neurips_20XX}` |
| ICLR | `%\iclrfinalcopy` | `\iclrfinalcopy` |

For any other style, read its options. If the only non-anonymous option prints a proceedings or
"accepted" line, ask the user before using it.

What the script does, each because arXiv publishes the source or rejects the upload otherwise:

- `\pdfoutput=1` first, so arXiv runs pdfLaTeX;
- every TeX comment removed; annotation macros (`--notes`, plus `todo`, `TODO`) dropped when unused,
  and the build stops when one is still used in the text;
- only the files the compile reads (from latexmk's `.fls`), plus the `.bbl`; the `.bib`, unused
  template files (with their "First Author" placeholders) and figures the paper no longer includes stay out;
- **a figure PDF named like a `.tex` beside it is renamed** `<name>_fig.pdf`, and its
  `\includegraphics` follows. arXiv deletes `foo.pdf` next to `foo.tex` as a build product, so a
  figure wrapper `figures/x.tex` that includes `figures/x.pdf` loses its figure on upload. That is
  what arXiv's "file not found: figures/x.pdf, used by main.tex" means.

It checks, and exits non-zero on any failure: the package compiles on its own; its PDF text equals
that of the same tree with comments kept, so stripping changed nothing; no `??`; no review-mode text
("Anonymous … submission", "CONFIDENTIAL REVIEW COPY"); no comment left; no `--leak` pattern in any
`.tex`; no Title/Author/Subject/Keywords metadata in any figure PDF. It prints the line for arXiv's
Comments field: pages, figures and tables, counted from the `.aux`.

After the build, render page 1 of `<out>/<name>.pdf` and look at the author block, the link and the footnote.

## Step 4: upload

- Upload `arxiv.tar.gz` whole; arXiv unpacks it and finds `main.tex`.
- Compare arXiv's preview with `<name>.pdf`: same page count, references resolved, every figure
  there. arXiv's TeX Live can be older than the local one; when its log shows an error the local
  build did not, fix it in the front matter or the swap, never by editing the frozen tree.
- An upload error names a file: rebuild with the fix in the script or the flags, never by editing
  the tarball by hand, so the next version builds the same way.

## Step 5: the form

| Field | What to put |
|---|---|
| Title | The paper's title, with macros expanded |
| Authors | `First Last, First Last, ...`, first names first, no affiliations, no "et al." |
| Abstract | The paper's abstract as plain text: macros expanded (`\method` to the name), `\,` and `~` to a space, `--` to `-`, no LaTeX left; at most 1920 characters. arXiv links URLs by itself, so end it with `Project page: <url>` |
| Comments | The script's line, e.g. `N pages, F figures, T tables`. Whether to name a venue under review is the user's call |
| Report number, Journal reference, DOI | Blank until there is one |
| ACM class | Optional, semicolon-separated (e.g. `I.2.9; I.2.10` for robotics and vision) |
| MSC class | Blank unless it is a mathematics paper |

Also asked: license (the user's choice) and the primary category plus cross-lists (propose them,
the user confirms). Submissions in before 14:00 US Eastern are announced the next business day.

## Step 6: after the announcement

Add an arXiv button and the `eprint` to the page's BibTeX, then republish the page (Step 1's copy, commit, push).
