"""Tests for skills/paper-polish/scripts/check_edits.py — the number multiset that step 5 compares before and after
an edit. A sign, an exponent and a numeric superscript are part of the number; a subscript is part of a name."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "skills" / "paper-polish" / "scripts" / "check_edits.py"

spec = importlib.util.spec_from_file_location("check_edits", SCRIPT)
check_edits = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_edits)


def numbers(text):
    return check_edits.tokens(text)[0]


@pytest.mark.parametrize("before, after, removed, added", [
    ("The gain is -0.8 points.", "The gain is -1.8 points.", "-0.8", "-1.8"),
    ("We train with a learning rate of 3e-4.", "We train with a learning rate of 3e-5.", "3e-4", "3e-5"),
    ("The weight decay is 1e-3.", "The weight decay is 1e-2.", "1e-3", "1e-2"),
    ("The tolerance is $10^{-4}$.", "The tolerance is $10^{-5}$.", "-4", "-5"),
    ("It reports top-1 accuracy.", "It reports top-5 accuracy.", "1", "5"),
    ("The score drops by -2.1.", "The score drops by -3.4.", "-2.1", "-3.4"),
    ("The score drops by $-2.1$.", "The score drops by $−3.4$.", "-2.1", "-3.4"),
])
def test_changed_number_is_reported_whole(before, after, removed, added):
    x, y = numbers(before), numbers(after)
    assert x - y == Counter([removed])
    assert y - x == Counter([added])


@pytest.mark.parametrize("before, after", [
    ("We compare with GPT-4 on all tasks.", "We compare against GPT-4 on every task."),
    ("The $\\ell_{2}$ loss is used.", "We use the $\\ell_{1}$ loss."),
    ("The loss is $x^{\\top} A x$.", "The loss is $x^{T} A x$."),
    ("Accuracy is -0.8 lower.", "Accuracy is −0.8 lower."),
    ("It uses 1--5 steps.", "It takes 1--5 steps."),
])
def test_unchanged_number_is_not_reported(before, after):
    assert numbers(before) == numbers(after)


def test_range_states_both_ends():
    assert numbers("It takes 1--5 steps on ResNet50.") == Counter(["1", "5"])


def test_cli_reports_the_signed_number(tmp_path):
    orig, edited = tmp_path / "orig.tex", tmp_path / "edited.tex"
    orig.write_text("Intro.\n\nThe score drops by -2.1 on GPT-4.\n", encoding="utf-8")
    edited.write_text("Intro.\n\nThe score drops by -3.4 on GPT-4.\n", encoding="utf-8")
    out = subprocess.run([sys.executable, str(SCRIPT), str(orig), str(edited), "--scope", "3"],
                         capture_output=True, text=True)
    assert out.returncode == 1
    assert "numbers: removed {'-2.1': 1} added {'-3.4': 1}" in out.stdout
