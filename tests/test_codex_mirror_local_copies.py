"""A Codex mirror's references/ and scripts/ are copies of the mainline skill's, not a second version.

Only a file that names the reviewer call (a host-specific tool) may differ.
"""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
MAIN = REPO_ROOT / "skills"
CODEX = MAIN / "skills-codex"
MIRRORED = ("rebuttal", "novelty-check")
HOST_SPECIFIC = {"rebuttal/references/stress-test.md"}
# mirrors whose SKILL.md is the mainline's word for word, but for the script path a Codex host spells without
# CLAUDE_SKILL_DIR; their scripts stay in the mainline skill
BODY_MIRRORED = ("overleaf-sync", "paper-table-craft")
SKILL_DIR = re.compile(r"\$\{CLAUDE_SKILL_DIR:-(\$ARIS_REPO/skills/[^}]+)\}")


def files(root: Path) -> set[str]:
    return {
        str(p.relative_to(root))
        for sub in ("references", "scripts")
        for p in (root / sub).rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    }


def test_mirror_references_and_scripts_match_mainline() -> None:
    for skill in MIRRORED:
        assert files(CODEX / skill) == files(MAIN / skill), skill
        for rel in sorted(files(MAIN / skill)):
            if f"{skill}/{rel}" in HOST_SPECIFIC:
                continue
            assert (CODEX / skill / rel).read_bytes() == (MAIN / skill / rel).read_bytes(), f"{skill}/{rel}"


def test_host_specific_copies_name_no_claude_side_tool() -> None:
    for rel in HOST_SPECIFIC:
        text = (CODEX / rel).read_text(encoding="utf-8")
        for needle in ("mcp__codex__codex", "codex-reply", "threadId"):
            assert needle not in text, f"{rel}: {needle}"


def test_body_mirrors_match_mainline() -> None:
    for skill in BODY_MIRRORED:
        main = SKILL_DIR.sub(r"\1", (MAIN / skill / "SKILL.md").read_text(encoding="utf-8"))
        assert (CODEX / skill / "SKILL.md").read_text(encoding="utf-8") == main, (
            f"copy skills/{skill}/SKILL.md to skills/skills-codex/{skill}/, "
            "writing ${CLAUDE_SKILL_DIR:-$ARIS_REPO/skills/<name>} as $ARIS_REPO/skills/<name>"
        )
        refs = {p.relative_to(MAIN / skill) for p in (MAIN / skill / "references").rglob("*") if p.is_file()}
        assert refs == {p.relative_to(CODEX / skill) for p in (CODEX / skill / "references").rglob("*") if p.is_file()}
        for rel in refs:
            assert (CODEX / skill / rel).read_bytes() == (MAIN / skill / rel).read_bytes(), f"{skill}/{rel}"
