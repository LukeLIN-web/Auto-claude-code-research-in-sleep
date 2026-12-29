"""research-review's prompt files carry the shared-references templates unchanged.

The expected text is rebuilt here from the fences by a separate regex, so a
fault in the script's own fence walk does not pass the test.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILLS = REPO_ROOT / "skills"
SCRIPT = SKILLS / "research-review" / "scripts" / "build_prompts.py"
REFS = SKILLS / "shared-references"

BRIEF = "/review/RESEARCH_REVIEW_REQUEST.md"
INPUT = "Manuscript: /review/main.pdf (the compiled PDF; the whole submission)"
POLICY = "/review/manuscript-craft.md"
FORM = "Overall Recommendation\n4: Weak accept\n[AC only] Flags"


def fence_body(name: str, heading: str) -> str:
    text = (REFS / name).read_text(encoding="utf-8")
    match = re.search(re.escape(heading) + r"[^\n]*\n.*?^```[^\n]*\n(.*?)\n^```", text, re.S | re.M)
    assert match, (name, heading)
    return match.group(1)


def fill(template: str) -> str:
    input_field = f"Review brief: {BRIEF}\n{INPUT}"
    for field, value in {
        "[VENUE]": "NeurIPS",
        "[SECTION POLICY]": POLICY,
        "[MANUSCRIPT / PROJECT CONTEXT]": input_field,
        "[PATHS TO MANUSCRIPT FILES]": input_field,
        "[PATHS TO MANUSCRIPT / SUPPLEMENT FILES]": input_field,
        "[VENUE FORM]": "VENUE FORM",
        "[RATING SCALE]": "RATING SCALE",
        "[FULL ANONYMOUS MANUSCRIPT — plain text or extracted PDF text]": input_field,
    }.items():
        template = template.replace(field, value)
    return template


def run(script: Path, out: Path, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(script), "--out", str(out), "--brief", BRIEF, *extra],
        capture_output=True, text=True,
    )


def round1(script: Path, out: Path, *extra: str) -> subprocess.CompletedProcess:
    return run(script, out, "--venue", "NeurIPS", "--input", INPUT, "--section-policy", POLICY, *extra)


def form_file(folder: Path) -> str:
    path = folder / "form.txt"
    path.write_text(FORM, encoding="utf-8")
    return str(path)


def test_round1_prompts_are_the_filled_fences(tmp_path: Path) -> None:
    assert round1(SCRIPT, tmp_path, "--venue-form", form_file(tmp_path)).returncode == 0
    logic = (tmp_path / "logic_prompt.txt").read_text(encoding="utf-8")
    structure = (tmp_path / "structure_prompt.txt").read_text(encoding="utf-8")
    float_map = fence_body("review-float-map.md", "## The block")

    assert logic.startswith(f"Read the review brief at {BRIEF}.\n")
    scale = fence_body("reviewer-personas.md", "### The ten-point scale")
    assert scale.startswith("RATING SCALE\n")
    tail = "\n\nVENUE FORM\n" + FORM + "\n\n" + scale + "\n"
    assert logic.endswith("\n\n" + fill(fence_body("reviewer-personas.md", "## 7. P3")) + tail)
    assert "Trust nothing" not in logic
    for prompt in (logic, structure):
        assert "do not load an installed skill or start another review" in prompt.split("\n\n")[0]
    assert structure.startswith(f"Read the review brief at {BRIEF}.\n")
    assert structure.endswith(
        "\n\n" + fill(fence_body("reviewer-personas.md", "## 8. P4")) + "\n\n" + float_map + "\n"
    )
    for prompt in (logic.removesuffix(tail), structure):
        assert not re.search(r"\[[A-Z]{2,}[^\]\n]*\]", prompt)


def test_a_manuscript_without_the_venue_form_stops_the_script(tmp_path: Path) -> None:
    result = round1(SCRIPT, tmp_path)
    assert result.returncode != 0 and "--venue-form" in result.stderr
    assert not (tmp_path / "logic_prompt.txt").exists()


def test_p1_is_sent_when_asked_for_and_for_an_idea(tmp_path: Path) -> None:
    for extra in (["--persona", "P1"], ["--logic-only"]):
        assert round1(SCRIPT, tmp_path, *extra).returncode == 0
        logic = (tmp_path / "logic_prompt.txt").read_text(encoding="utf-8")
        assert logic.endswith("\n\n" + fill(fence_body("reviewer-personas.md", "## 2. P1")) + "\n")


def test_p2_and_logic_only(tmp_path: Path) -> None:
    assert round1(SCRIPT, tmp_path, "--persona", "P2", "--logic-only").returncode == 0
    assert not (tmp_path / "structure_prompt.txt").exists()
    logic = (tmp_path / "logic_prompt.txt").read_text(encoding="utf-8")
    assert logic.endswith("\n\n" + fill(fence_body("reviewer-personas.md", "## 3. P2")) + "\n")


def test_follow_up_round_points_at_the_updated_brief(tmp_path: Path) -> None:
    assert run(SCRIPT, tmp_path, "--round", "2").returncode == 0
    head = f"Read the updated review brief at {BRIEF}.\n"
    assert (tmp_path / "logic_prompt_round2.txt").read_text(encoding="utf-8").startswith(head)
    structure = (tmp_path / "structure_prompt_round2.txt").read_text(encoding="utf-8")
    assert structure.startswith(head)
    assert structure.endswith("\n" + fence_body("review-float-map.md", "## The block") + "\n")


def test_a_field_left_unfilled_stops_the_script(tmp_path: Path) -> None:
    script = tmp_path / "skills" / "research-review" / "scripts" / "build_prompts.py"
    refs = tmp_path / "skills" / "shared-references"
    script.parent.mkdir(parents=True)
    refs.mkdir(parents=True)
    shutil.copy(SCRIPT, script)
    for name in ("reviewer-personas.md", "review-float-map.md", "manuscript-craft.md"):
        shutil.copy(REFS / name, refs / name)
    personas = refs / "reviewer-personas.md"
    text = personas.read_text(encoding="utf-8")
    personas.write_text(text.replace("[VENUE]", "[TARGET VENUE]"), encoding="utf-8")

    result = round1(script, tmp_path / "out", "--venue-form", form_file(tmp_path))
    assert result.returncode != 0
    assert "[TARGET VENUE]" in result.stderr
    assert not (tmp_path / "out" / "logic_prompt.txt").exists()


def test_pdf_only_mode_writes_the_brief_the_policy_copy_and_the_scope_sentence(tmp_path: Path) -> None:
    pdf = tmp_path / "main.pdf"
    pdf.write_bytes(b"%PDF-1.5\n")
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--pdf", str(pdf), "--venue", "NeurIPS",
         "--venue-form", form_file(tmp_path), "--status", "pages 1-9 are frozen"],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    scope = f"Your working directory {tmp_path} is the whole submission. Read nothing outside it."
    brief = (tmp_path / "brief.md").read_text(encoding="utf-8")
    assert f"The PDF: {pdf}" in brief and "Status: pages 1-9 are frozen" in brief
    assert "Submission target: NeurIPS." in brief
    assert (tmp_path / "manuscript-craft.md").read_bytes() == (REFS / "manuscript-craft.md").read_bytes()
    logic = (tmp_path / "logic_prompt.txt").read_text(encoding="utf-8")
    structure = (tmp_path / "structure_prompt.txt").read_text(encoding="utf-8")
    for prompt in (logic, structure):
        assert prompt.startswith(f"Read the review brief at {tmp_path / 'brief.md'}.\n")
        assert prompt.count(scope) == 1
        assert f"Manuscript: {pdf} (the compiled PDF; the whole submission)" in prompt
    assert str(tmp_path / "manuscript-craft.md") in structure

    (tmp_path / "round2.md").write_text("updated", encoding="utf-8")
    again = subprocess.run(
        [sys.executable, str(SCRIPT), "--pdf", str(pdf), "--round", "2", "--brief", str(tmp_path / "round2.md")],
        capture_output=True, text=True,
    )
    assert again.returncode == 0, again.stderr
    assert scope in (tmp_path / "logic_prompt_round2.txt").read_text(encoding="utf-8")


def test_the_section_policy_is_copied_beside_the_prompts(tmp_path: Path) -> None:
    round1_args = ("--venue", "NeurIPS", "--input", INPUT, "--persona", "P2")
    out = tmp_path / "prompts"
    assert run(SCRIPT, out, *round1_args).returncode == 0
    policy = out / "manuscript-craft.md"
    assert policy.read_bytes() == (REFS / "manuscript-craft.md").read_bytes()
    structure = (out / "structure_prompt.txt").read_text(encoding="utf-8")
    assert str(policy) in structure and str(REPO_ROOT) not in structure

    for folder, extra in (("idea", [*round1_args, "--logic-only"]), ("round2", ["--round", "2"]),
                          ("own", [*round1_args, "--section-policy", POLICY])):
        assert run(SCRIPT, tmp_path / folder, *extra).returncode == 0
        assert not (tmp_path / folder / "manuscript-craft.md").exists()


def test_a_saved_venue_form_is_taken_by_name(tmp_path: Path) -> None:
    saved = SKILLS / "peer-review" / "references" / "venue-forms" / "icml2027.txt"
    assert round1(SCRIPT, tmp_path, "--venue-form", "icml2027").returncode == 0
    logic = (tmp_path / "logic_prompt.txt").read_text(encoding="utf-8")
    assert "\n\nVENUE FORM\n" + saved.read_text(encoding="utf-8").strip() + "\n\nRATING SCALE\n" in logic

    unknown = round1(SCRIPT, tmp_path / "unknown", "--venue-form", "nosuchvenue2027")
    assert unknown.returncode != 0
    assert "nosuchvenue2027" in unknown.stderr and "icml2027" in unknown.stderr
    assert not (tmp_path / "unknown").exists()


def test_without_pdf_the_prompts_carry_no_scope_sentence(tmp_path: Path) -> None:
    assert round1(SCRIPT, tmp_path, "--persona", "P2").returncode == 0
    assert "Your working directory" not in (tmp_path / "logic_prompt.txt").read_text(encoding="utf-8")
