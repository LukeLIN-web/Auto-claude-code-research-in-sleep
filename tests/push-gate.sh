#!/usr/bin/env bash
# What CI runs on a push, in one command: `push-shared-main.sh --gate 'bash tests/push-gate.sh'`. About a minute.
# A LaTeX installation has to be on PATH, or the tests that compile a paper are skipped. Needs `uv`, which brings pytest.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tools/check_skills_inventory.py
python3 tools/privacy_check.py --range origin/main HEAD
bash tools/lint_skills_helpers.sh
command -v pdflatex > /dev/null || echo "push-gate: no pdflatex on PATH, so the tests that compile a paper are skipped" >&2
uv run --no-project --with pytest --with pytest-xdist --with httpx --with pyyaml python -m pytest -q tests
