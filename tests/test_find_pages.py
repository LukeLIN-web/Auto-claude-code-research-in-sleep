"""find_pages.py: the line ranges a long page is read in, one tool result each."""
import importlib.util
import subprocess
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
    assert find_pages.ranges("x\n" + "y" * 30000 + "\nz\n") == "1-1, 2-2 (30001 bytes), 3-3"


def test_a_wide_outline_is_cut_to_one_read():
    out = find_pages.cut_to_fit([f"{n}:- [ ] " + "x字" * 250 for n in range(200)])
    assert len(out.encode()) <= find_pages.ONE_READ  # the cap counts bytes, and a Chinese character is three
    assert len(out.splitlines()) == 200


def test_added_lines_come_in_parts_that_fit_and_lose_nothing():
    lines = ["a" * 60_000, "", "字" * 20_001, "b" * 100] + ["c" * 9_000] * 5
    got = find_pages.parts(lines)
    assert all(len(p.encode()) <= find_pages.ONE_READ for p in got)
    assert "".join(got).replace("\n", "") == "".join(lines)


def test_ledger_outline_and_added_part(tmp_path, capsys):
    def git(*args):
        subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@t", *args],
                       check=True, capture_output=True)

    page = tmp_path / "todo.md"
    page.write_text("# plan\n- [x] done\n- [ ] old\n")
    git("init"), git("add", "todo.md"), git("commit", "-m", "idea2todo: first")
    page.write_text(page.read_text() + "- [ ] new\n")
    git("commit", "-am", "add an item")
    assert find_pages.ledger(page, None) == 0
    out = capsys.readouterr().out
    assert out.startswith("1:# plan\n3:- [ ] old\n4:- [ ] new\n") and "1 part(s)" in out
    assert find_pages.ledger(page, 1) == 0
    assert capsys.readouterr().out == "- [ ] new\n"
    assert find_pages.ledger(page, 2) == 2
