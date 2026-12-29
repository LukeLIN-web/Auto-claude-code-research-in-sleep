# Releasing a dataset, videos or weights

Read before a Hugging Face upload. `../SKILL.md` holds what every release shares: the account, and how little text.

## The dataset viewer is the table

A Hugging Face dataset is read in its viewer, so make the viewer the table (user 2026-12-18
「加到数据集的列啊」「尽量多分几列，而不是都合一起，成功一列 失败一列」):

- one row per example, every field its own column (benchmark, model, task, label ...);
- every video or image its own column, never tiled into one clip: put a `metadata.jsonl` beside
  the files with one `<column>_file_name` key per file (`success_main_file_name`,
  `failure_wrist_file_name`), paths relative to that `metadata.jsonl`;
- a column cannot be empty, so sources with different column sets (different cameras) each get a
  config in the card's `configs:` block, `data_files: "<dir>/**"`;
- check each config with
  `https://datasets-server.huggingface.co/first-rows?dataset=<repo>&config=<c>&split=train` and
  `https://datasets-server.huggingface.co/size?dataset=<repo>`: the columns and the row count must equal ours. A large
  upload lands in several commits, and the viewer may convert an early one and stop there, so after the last file push
  one small commit to the card and check again (it can take more than 20 minutes).

## Hub limits

- Requests are limited per five minutes (about 1,000 with a free account's token, 500 without one), and every small file
  costs some, in our upload and in the readers' download. Pack thousands of small files into one parquet or archive.
  When the loader needs them separate, upload with `upload_folder`, one commit per folder (`upload_large_folder` hits the
  limit within minutes), and put
  `HF_HUB_DISABLE_XET=1` before the README's download command.
- Private storage has a quota: check it before staging tens of GB in a private repo. Past it, ask the user whether to
  upload straight to a public one after the scan.

## Videos play at real speed

One second of video is one second of the episode (user 2026-12-18「正常速度，不要快放」). Before
upload, check how many sim or control steps each recorded frame spans and set the frame rate to
match. If the real speed cannot be recovered, leave the video out.

## Before and after the upload

- Before: run the privacy scan of `../SKILL.md` on the directory, then open by hand what it lists as not read. Check
  first: a file deleted later stays in the repo's history.
- After: download into an empty directory, without a token when the repo is public, and follow the
  README as written: every file and command it names must work. For a large dataset, a sample of
  each config is enough.
