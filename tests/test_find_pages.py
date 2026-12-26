"""find_pages.py: the line ranges a long page is read in, one tool result each."""
import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/genidea/scripts/find_pages.py"
spec = importlib.util.spec_from_file_location("find_pages", SCRIPT)
find_pages = importlib.util.module_from_spec(spec)
spec.loader.exec_module(find_pages)


def test_a_page_that_fits_gets_no_ranges():
    assert find_pages.ranges("a line\n" * 100) == ""


def test_ranges_cover_every_line_once_and_fit():
    text = ("a" * 100 + "\n") * 600
    cut = [tuple(map(int, r.split("-"))) for r in find_pages.ranges(text).split(", ")]
    assert [n for a, b in cut for n in range(a, b + 1)] == list(range(1, 601))
    assert all((b - a + 1) * 101 <= find_pages.ONE_READ for a, b in cut)


def test_a_line_too_long_for_one_read_stands_alone():
    assert find_pages.ranges("x\n" + "y" * 30000 + "\nz\n") == "1-1, 2-2 (30001 characters), 3-3"
