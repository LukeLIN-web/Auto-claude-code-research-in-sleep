#!/usr/bin/env bash
# Build a paper outside its directory, run the gates on the result, and say what a change added.
#
# usage: build_and_check.sh <paper dir> <OUT> [--ref REF] [--base REF] [--render PAGES] [--sheet PAGES]
#                           [--leak REGEX] [--root main.tex] [--engine pdflatex|xelatex|lualatex]
#
#   OUT             build directory, outside <paper dir>; holds main.pdf, main.aux, main.log, and base/ with --base
#   --ref REF       build that commit instead of the files as they stand (in a clone other sessions edit, use HEAD:
#                   a half-finished edit of theirs is then not compiled)
#   --base REF      build that commit too, and report only what is new since: labels renumbered, pages whose text
#                   changed, pages that only moved
#   --render PAGES  also write those pages as OUT/page-N.png: numbers, labels, and with --base `changed`, e.g. 3,7-9
#                   or tab:main,fig:cost or changed. `changed` is the pages whose text changed, plus one contact sheet
#                   of those that only moved, OUT/moved.png; it is the default with --base, and `none` turns it off
#   --sheet PAGES   one contact sheet of those pages, OUT/sheet.png, e.g. 14-20 or changed
#   --leak REGEX    the project's own words that may not ship (host names, hardware), on top of check_tex.py's
#
# exit 0: the gates pass (with --base: nothing new fails). 1: a gate fails. 2: no PDF, or a wrong call.
# The gates: no undefined \ref, no Overfull \hbox, no oversized floats, check_tex.py, check_table_font.py.
# Undefined citations, figures with type under 7.5 pt, short last lines and check_tex.py's WARN lines never fail. The
# last line is the verdict.
set -uo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
table_font="$here/../../paper-table-craft/scripts/check_table_font.py"

die() { echo "build_and_check: $*" >&2; exit 2; }

ref='' base='' render='' sheet='' leak='' root=main.tex engine=pdflatex pos=()
while [ $# -gt 0 ]; do
  case "$1" in
    --ref|--base|--render|--sheet|--leak|--root|--engine) [ $# -ge 2 ] || die "$1 needs a value"; declare "${1#--}=$2"; shift 2 ;;
    -h|--help) sed -n '2,/^set /{/^set /d;s/^# \{0,1\}//;p}' "${BASH_SOURCE[0]}"; exit 0 ;;
    -*) die "unknown option $1" ;;
    *) pos+=("$1"); shift ;;
  esac
done
[ ${#pos[@]} -eq 2 ] || die "needs <paper dir> and <OUT>; --help prints the usage"
[[ -n "$base" || ",$render,$sheet," != *,changed,* ]] || die "--render changed needs --base, and so does --sheet changed"
case "$render" in '') render="${base:+changed}" ;; none) render='' ;; esac
paper="$(realpath -e "${pos[0]}")" || die "no directory ${pos[0]}"
out="$(realpath -m "${pos[1]}")"
[[ "$out/" != "$paper/"* ]] || die "OUT is inside the paper directory, which holds only the paper's own files"
case "$engine" in
  pdflatex) flag=-pdf ;; xelatex) flag=-pdfxe ;; lualatex) flag=-pdflua ;; *) die "unknown engine $engine" ;;
esac
command -v latexmk >/dev/null || die "no latexmk on PATH; the project's paper rules say where its TeX Live is"
job="$(basename "$root" .tex)"

py() { if command -v uv >/dev/null; then uv run -q --with pymupdf --script "$@"; else python3 "$@"; fi; }

# build <src> <out>: exit 2 unless a PDF comes out. max_print_line keeps each warning on one line of the log.
build() {
  mkdir -p "$2"
  (cd "$1" && max_print_line=2000 latexmk $flag -g -interaction=nonstopmode -halt-on-error -outdir="$2" "$root") \
    > "$2/compile.log" 2>&1 && return
  echo "FAIL: $root does not build; log: $2/$job.log"
  grep -A4 '^!' "$2/$job.log" | head -20
  grep -hE "^(I couldn't|I found no|Repeated entry|Illegal|I was expecting)" "$2/$job.blg" 2>/dev/null | head
  tail -5 "$2/compile.log"
  exit 2
}

# archive <ref> <dir>: the committed files of that ref, without touching the clone
archive() {
  rm -rf "$2" && mkdir -p "$2"
  git -C "$paper" archive "$1" | tar -x -C "$2" || die "cannot read $1 from $paper"
}

# logged <log> <regex>: the log's lines that match, each after the .tex being read there. TeX prints "(file" when it
# opens a file and ")" when it closes it; an \hbox message continues on the next line with the box's own text, whose
# parentheses are the paper's. "at lines 77--1" is a file's last paragraph, which TeX ends in the file after it.
logged() {
  python3 - "$@" <<'PY'
import re, sys
lines, wanted, stack = open(sys.argv[1], encoding="utf-8", errors="replace").read().splitlines(), re.compile(sys.argv[2]), []
i, closed = 0, "?"
while i < len(lines):
    line = lines[i]
    box = re.match(r"(Overfull|Underfull|Loose|Tight) \\hbox", line)
    if wanted.match(line):
        source = next((name for name in reversed(stack) if name.endswith(".tex")), "?")
        at = re.search(r"at lines (\d+)--(\d+)", line)
        source = closed if at and int(at[1]) > int(at[2]) else source
        print(f"{source}: {line}" + (f" {lines[i + 1]}" if box and i + 1 < len(lines) else ""))
    if box:
        i += 2
        continue
    for name, close in re.findall(r"\(((?:[^\s()]*/)?[^\s()/]+\.\w+)?|(\))", line):
        if not close:
            stack.append(name.removeprefix("./"))
        elif stack:
            name = stack.pop()
            closed = name if name.endswith(".tex") else closed
    i += 1
PY
}

# checks <src> <out>: each gate's findings, one per line, in <out>/*.txt
checks() {
  python3 "$here/check_tex.py" "$1/$root" --aux "$2/$job.aux" ${leak:+--leak "$leak"} > "$2/tex.all" 2>&1
  [ $? -le 1 ] || { cat "$2/tex.all"; die "check_tex.py did not run"; }
  sed '$d' "$2/tex.all" | grep -v '^WARN' > "$2/check_tex.txt"
  grep '^WARN' "$2/tex.all" > "$2/warnings.txt"
  if py "$table_font" "$2/$job.pdf" > "$2/font.all" 2>&1 || grep -q '^no table captions found' "$2/font.all"
  then : > "$2/table_font.txt"
  else cp "$2/font.all" "$2/table_font.txt"; fi
  py "$table_font" "$2/$job.pdf" --figures > "$2/figures.all" 2>&1
  grep ' UNDER ' "$2/figures.all" > "$2/figure_font.txt"
  py "$here/check_runts.py" "$2/$job.pdf" > "$2/runts.all" 2>&1
  tail -1 "$2/runts.all" | grep -q '^runts' || { cat "$2/runts.all"; die "check_runts.py did not run"; }
  sed '$d' "$2/runts.all" > "$2/runts.txt"
  logged "$2/$job.log" 'Overfull \\hbox' > "$2/overfull.txt"
  logged "$2/$job.log" 'LaTeX Warning: Float too large' > "$2/oversized_floats.txt"
  grep -oP "Warning: Reference \`\K[^']+" "$2/$job.log" | sort -u > "$2/undefined_refs.txt"
  grep -oP "Warning: Citation \`\K[^']+" "$2/$job.log" | sort -u > "$2/undefined_citations.txt"
}

# fresh <name>: the lines of OUT/<name>.txt that the base does not have, positions ignored. A long caption is not new
# when the base has one at least that long in the same file. A figure's largest type is left out: a word of the text
# beside it can fall inside the measured box, and its smallest type is what the warning is about.
fresh() {
  if [ -z "$base" ]; then cat "$out/$1.txt"; return; fi
  python3 - "$out/base/$1.txt" "$out/$1.txt" <<'PY'
import collections, re, sys
key = lambda s: re.sub(r"(?<=: caption is )\d+ chars.*|(?<=\.tex):\d+|^p\d+ (left|right|full)|^Figure \S+|\bp\.\d+|max +[\d.]+ pt .*?(?=  UNDER )|at lines? \d+(?:--\d+)?|on input line \d+|\([\d.]+pt too wide\)", "", s)
chars = lambda s: int((re.search(r": caption is (\d+) chars", s) or "00")[1])
old = collections.defaultdict(list)
for line in open(sys.argv[1], encoding="utf-8", errors="replace"):
    old[key(line)].append(chars(line))
for line in open(sys.argv[2], encoding="utf-8", errors="replace"):
    known = [n for n in old[key(line)] if n >= chars(line)]
    if known:
        old[key(line)].remove(min(known))
    else:
        print(line, end="")
PY
}

failed=()
# report <name> <what> <gate|note|count>: how many, then the lines (only the new ones with a base).
# gate: any line fails the run; count: the lines stay in OUT/<name>.txt, except new ones
report() {
  local lines n all; lines="$(fresh "$1")"; n=$(grep -c . <<< "$lines"); all=$(wc -l < "$out/$1.txt")
  if [ -n "$base" ]; then echo "$2: $n new, $all in all"; else echo "$2: $n"; fi
  [ "$n" -gt 0 ] || return
  if [ "$3" = count ] && [ -z "$base" ]; then echo "  listed in $out/$1.txt"; else echo "  ${lines//$'\n'/$'\n'  }"; fi
  [ "$3" != gate ] || failed+=("$2")
}

src="$paper"; what="the files as they stand"
if [ -n "$ref" ]; then archive "$ref" "$out/.src"; src="$out/.src"; what="$ref $(git -C "$paper" rev-parse --short "$ref")"; fi
[ -f "$src/$root" ] || die "no $root in $src"
build "$src" "$out"; checks "$src" "$out"
if [ -n "$base" ]; then archive "$base" "$out/base/.src"; build "$out/base/.src" "$out/base"; checks "$out/base/.src" "$out/base"; fi

echo "built $what: $out/$job.pdf"
[ -z "$base" ] || echo "against $base $(git -C "$paper" rev-parse --short "$base")"
rm -f "$out"/page-*.png "$out/moved.png" "$out/sheet.png"
pages="$(py "$here/pdf_pages.py" "$out/$job.pdf" ${base:+"$out/base/$job.pdf"} --render "$render" --sheet "$sheet")" \
  || die "pdf_pages.py did not run"
grep -v '^render' <<< "$pages"
report undefined_citations "undefined citations (the bibliography is read-only; missing keys go to /bib-links-page)" count
echo "short last lines: $(wc -l < "$out/runts.txt") (cleared at /paper-polish, not while editing; $out/runts.txt)"
report warnings "warnings" note
[ -n "$leak" ] || echo "  no --leak given: only the built-in path pattern was searched"
report figure_font "figure type under 7.5 pt (a warning; usual causes in $out/figures.all)" note
report undefined_refs 'undefined \ref' gate
report overfull 'Overfull \hbox' gate
report oversized_floats 'Float too large' gate
report check_tex "check_tex" gate
report table_font "table type size" gate
grep '^render' <<< "$pages"
if [ ${#failed[@]} -gt 0 ]; then
  echo "FAIL: $(printf '%s; ' "${failed[@]}" | sed 's/; $//')"; exit 1
fi
if [ -n "$base" ]; then echo "OK: nothing new since $base fails a gate"; else echo "OK: the gates pass"; fi
