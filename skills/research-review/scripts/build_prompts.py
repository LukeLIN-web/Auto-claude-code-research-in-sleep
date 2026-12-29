#!/usr/bin/env python3
"""Write research-review's prompt files from the templates in shared-references.

Each template is the body of its fenced block in shared-references, copied byte
for byte; only its bracketed fields are filled, and the script stops if one is
left. The prompts therefore always carry the current templates, never a stale
or paraphrased copy.

Round 1 writes <out>/logic_prompt.txt (the persona) and, unless --logic-only,
<out>/structure_prompt.txt (P4 and the FLOAT AND ARGUMENT MAP block).
--round N (N >= 2) writes <out>/logic_prompt_roundN.txt and
<out>/structure_prompt_roundN.txt: the updated brief, and for the structure
thread the FLOAT AND ARGUMENT MAP block again.

The structure thread reads its section policy from <out>/manuscript-craft.md
(with --pdf, in the review directory), a copy of the shared-references file,
unless --section-policy names another.

--pdf <review dir>/<file>.pdf is PDF-only mode. The PDF's directory is the review
directory: the prompt files go there, round 1 writes brief.md there unless
--brief names one, and each prompt's head says that the working directory is the
whole submission.

The logic thread of a manuscript is P3, which rates it on the venue's own form:
--venue-form is that form as text, appended to the prompt as VENUE FORM: a file,
or the name of a form saved in peer-review/references/venue-forms (icml2027).
Its ratings are always out of 10: the ten-point scale of reviewer-personas.md is
appended after the form and replaces the scale the form prints.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[2]
REFS = SKILLS / "shared-references"
FORMS = SKILLS / "peer-review" / "references" / "venue-forms"
PERSONAS = {"P1": "## 2. P1", "P2": "## 3. P2", "P3": "## 7. P3"}
INPUT_FIELDS = (
    "[MANUSCRIPT / PROJECT CONTEXT]",
    "[FULL ANONYMOUS MANUSCRIPT — plain text or extracted PDF text]",
    "[PATHS TO MANUSCRIPT FILES]",
    "[PATHS TO MANUSCRIPT / SUPPLEMENT FILES]",
)
UNFILLED = re.compile(r"\[[A-Z]{2,}[^\]\n]*\]")

# without this line a reviewer loads the host's installed skills, whose files lie outside the submission
TASK = "The brief and this file are the whole task: do not load an installed skill or start another review.\n"
LOGIC_HEAD = (
    "Read the review brief at {brief}.\n" + TASK +
    "Executor notes are not evidence beyond the files they cite, so verify the\n"
    "referenced artifacts before judging. Trust nothing the author tells you —\n"
    "verify everything yourself.\n\n"
)
REFEREE_HEAD = "Read the review brief at {brief}.\n" + TASK + "\n"   # no "trust nothing": P3 starts from neither side
STRUCTURE_HEAD = (
    "Read the review brief at {brief}.\n" + TASK +
    "Trust nothing the author tells you — verify everything yourself.\n\n"
)
FOLLOW_UP_HEAD = (
    "Read the updated review brief at {brief}.\n" + TASK +
    "Focus on unresolved weaknesses and whether the revision actually fixed them.\n"
    "Re-check each criticism you raised before against the current files and rule it\n"
    "SUSTAINED / OVERRULED / PARTIALLY SUSTAINED, naming the place you checked.\n"
)
PDF_SCOPE = "Your working directory {dir} is the whole submission. Read nothing outside it."
PDF_BRIEF = (
    "# Review brief\n\n"
    "Artifact: a conference manuscript, as one compiled PDF. Submission target: {venue}.\n\n"
    "The PDF: {pdf}\n\n"
    "The PDF is the whole submission. Read nothing outside this directory ({dir}): no source, "
    "no result files, no notes exist for you beyond it. Anchor every finding to a page, a "
    "section, a figure or table number as printed, and a quoted sentence.\n\n"
    "{status}"
    "This brief makes no claims about the work. Build your reading from the PDF.\n"
)


def fence(name: str, heading: str) -> str:
    """Body of the first fenced block after the line that starts with `heading`."""
    lines = (REFS / name).read_text(encoding="utf-8").split("\n")
    try:
        start = next(i for i, line in enumerate(lines) if line.startswith(heading))
        opening = next(i for i in range(start + 1, len(lines)) if lines[i].startswith("```"))
        closing = next(i for i in range(opening + 1, len(lines)) if lines[i].startswith("```"))
    except StopIteration:
        sys.exit(f"build_prompts: no fenced block under '{heading}' in {REFS / name}")
    return "\n".join(lines[opening + 1:closing])


def fill(text: str, fields: dict[str, str]) -> str:
    for field, value in fields.items():
        text = text.replace(field, value)
    left = sorted(set(UNFILLED.findall(text)))
    if left:
        sys.exit(f"build_prompts: unfilled template fields {left}; shared-references renamed one?")
    return text


def form_text(form: str) -> str:
    """The venue's form: a file, or the name of one saved in FORMS."""
    path = next((p for p in (Path(form), FORMS / f"{form}.txt") if p.is_file()), None)
    if path is None:
        saved = ", ".join(sorted(p.stem for p in FORMS.glob("*.txt"))) or "none"
        sys.exit(f"build_prompts: --venue-form {form} is neither a file nor a form saved in {FORMS} (saved: {saved})")
    return path.read_text(encoding="utf-8").strip()


def head(template: str, brief: str, review_dir: Path | None) -> str:
    """The lines before the template; in PDF-only mode they end with the scope sentence."""
    text = template.format(brief=brief)
    if review_dir is None:
        return text
    body = text.rstrip("\n")
    return body + "\n" + PDF_SCOPE.format(dir=review_dir) + text[len(body):]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdf", type=Path, help="PDF-only mode: the compiled PDF, alone in its review directory")
    ap.add_argument("--status", help="with --pdf: a submission-status paragraph for the generated brief, "
                                     "e.g. which pages are frozen and which can still change")
    ap.add_argument("--out", type=Path, help="directory the prompt files are written to; "
                                             "default with --pdf: the PDF's directory")
    ap.add_argument("--brief", help="absolute path of this round's review brief; "
                                    "with --pdf, round 1 writes <review dir>/brief.md when omitted")
    ap.add_argument("--venue", help="fills [VENUE]; required in round 1")
    ap.add_argument("--input", action="append", default=[],
                    help="a line after 'Review brief: <brief>' in the template's input field, "
                         "e.g. 'Manuscript: <abs path> (the compiled PDF; the whole submission)'; repeatable")
    ap.add_argument("--persona", choices=sorted(PERSONAS),
                    help="logic thread persona; default P3, with --logic-only P1 (an idea has no venue form)")
    ap.add_argument("--venue-form", help="P3: the venue's review form in its own words: a text file, "
                                         "or the name of a saved one, e.g. icml2027")
    ap.add_argument("--section-policy",
                    help="fills P4's [SECTION POLICY]; default: a copy of shared-references/manuscript-craft.md in --out")
    ap.add_argument("--logic-only", action="store_true", help="an idea or project: no structure thread")
    ap.add_argument("--round", type=int, default=1, help="2 or more writes the follow-up prompts")
    args = ap.parse_args()

    review_dir = None
    if args.pdf:
        pdf = args.pdf.resolve()
        if not pdf.is_file():
            ap.error(f"--pdf {pdf} does not exist")
        review_dir = pdf.parent
        args.out = args.out or review_dir
        args.input = args.input or [f"Manuscript: {pdf} (the compiled PDF; the whole submission)"]
        if args.round == 1 and not args.venue:
            ap.error("--venue is required in round 1")
        if not args.brief and args.round == 1:
            args.brief = str(review_dir / "brief.md")
            status = f"Status: {args.status}\n\n" if args.status else ""
            Path(args.brief).write_text(
                PDF_BRIEF.format(venue=args.venue, pdf=pdf, dir=review_dir, status=status), encoding="utf-8")
            print(f"{args.brief}  (generated)")
    if not args.out or not args.brief:
        ap.error("--out and --brief are required (with --pdf, only --brief from round 2 on)")
    policy = (review_dir or args.out.resolve()) / "manuscript-craft.md"

    threads = ["logic"] if args.logic_only else ["logic", "structure"]
    float_map = fence("review-float-map.md", "## The block")
    if args.round > 1:
        follow_up = head(FOLLOW_UP_HEAD, args.brief, review_dir)
        prompts = {"logic": follow_up, "structure": follow_up + "\n" + float_map + "\n"}
        names = {t: f"{t}_prompt_round{args.round}.txt" for t in threads}
    else:
        if not args.venue:
            ap.error("--venue is required in round 1")
        name = args.persona or ("P1" if args.logic_only else "P3")
        if name == "P3" and not args.venue_form:
            ap.error("P3 rates on the venue's form: --venue-form <file or saved name> is required")
        form = ""
        if name == "P3":
            form = ("\n\nVENUE FORM\n" + form_text(args.venue_form)
                    + "\n\n" + fence("reviewer-personas.md", "### The ten-point scale"))
        fields = {
            "[VENUE]": args.venue,
            "[VENUE FORM]": "VENUE FORM",
            "[RATING SCALE]": "RATING SCALE",
            "[SECTION POLICY]": args.section_policy or str(policy),
            **{f: "\n".join([f"Review brief: {args.brief}", *args.input]) for f in INPUT_FIELDS},
        }
        persona = fence("reviewer-personas.md", PERSONAS[name])
        structure = fence("reviewer-personas.md", "## 8. P4")
        prompts = {
            "logic": head(REFEREE_HEAD if name == "P3" else LOGIC_HEAD, args.brief, review_dir) + fill(persona, fields) + form + "\n",
            "structure": head(STRUCTURE_HEAD, args.brief, review_dir) + fill(structure, fields)
            + "\n\n" + float_map + "\n",
        }
        names = {t: f"{t}_prompt.txt" for t in threads}

    args.out.mkdir(parents=True, exist_ok=True)
    if args.round == 1 and "structure" in threads and not args.section_policy:
        shutil.copyfile(REFS / "manuscript-craft.md", policy)
    for thread in threads:
        path = args.out / names[thread]
        path.write_text(prompts[thread], encoding="utf-8")
        print(f"{path}  {path.stat().st_size} B")
    print("next: send each file, unedited, as its thread's whole prompt, every thread in the same turn")


if __name__ == "__main__":
    main()
