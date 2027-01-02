import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "tools" / "semantic_scholar_fetch.py"


def load_module():
    spec = importlib.util.spec_from_file_location("semantic_scholar_fetch", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class FakeResponse:
    def __init__(self, payload):
        self._raw = json.dumps(payload).encode("utf-8")

    def read(self):
        return self._raw

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_request_json_retries_after_a_read_timeout(monkeypatch):
    semantic_scholar_fetch = load_module()
    monkeypatch.setattr(semantic_scholar_fetch.time, "sleep", lambda seconds: None)
    attempts = []

    def fake_urlopen(req, timeout=None):
        attempts.append(req.full_url)
        if len(attempts) == 1:
            raise TimeoutError("timed out")
        return FakeResponse({"data": []})

    monkeypatch.setattr(semantic_scholar_fetch.urllib.request, "urlopen", fake_urlopen)

    assert semantic_scholar_fetch._request_json("https://api.semanticscholar.org/graph/v1/paper/search") == {
        "data": []
    }
    assert len(attempts) == 2


def test_citations_are_paged_and_printed_newest_first(monkeypatch, capsys):
    semantic_scholar_fetch = load_module()
    pages = [
        {"offset": 0, "next": 1000, "data": [
            {"citingPaper": {"title": "Older", "externalIds": {"ArXiv": "2501.00001"}, "publicationDate": "2025-01-02"}},
            {"citingPaper": {"title": "Undated", "externalIds": None, "publicationDate": None, "year": None}}]},
        {"offset": 1000, "data": [
            {"citingPaper": {"title": "Newer", "externalIds": {"DOI": "10.1/x"}, "publicationDate": "2026-03-04"}}]},
    ]
    urls = []

    def fake_urlopen(req, timeout=None):
        urls.append(req.full_url)
        return FakeResponse(pages[len(urls) - 1])

    monkeypatch.setattr(semantic_scholar_fetch.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr("sys.argv", ["semantic_scholar_fetch.py", "citations", "2006.10685v2"])

    assert semantic_scholar_fetch.main() == 0
    out, err = capsys.readouterr()
    assert out.splitlines() == [
        "2026-03-04  -           Newer",
        "2025-01-02  2501.00001  Older",
        "-           -           Undated",
    ]
    assert err == "3 citations of 2006.10685v2\n"
    assert "/paper/ARXIV%3A2006.10685/citations?" in urls[0] and "offset=1000" in urls[1]


def test_a_withheld_reference_list_is_an_error(monkeypatch, capsys):
    semantic_scholar_fetch = load_module()
    monkeypatch.setattr(semantic_scholar_fetch.urllib.request, "urlopen",
                        lambda req, timeout=None: FakeResponse({"data": None}))
    monkeypatch.setattr("sys.argv", ["semantic_scholar_fetch.py", "references", "2006.10685"])

    assert semantic_scholar_fetch.main() != 0
    assert "no references list" in capsys.readouterr().err


def test_several_papers_go_one_file_each_and_a_failed_one_does_not_stop_the_rest(monkeypatch, capsys, tmp_path):
    semantic_scholar_fetch = load_module()
    asked = []

    def fake_urlopen(req, timeout=None):
        asked.append(req.full_url)
        if "2006.10685" in req.full_url:
            return FakeResponse({"data": None})
        return FakeResponse({"data": [
            {"citingPaper": {"title": "Newer", "externalIds": {"ArXiv": "2603.00001"}, "publicationDate": "2026-03-04"}}]})

    monkeypatch.setattr(semantic_scholar_fetch.urllib.request, "urlopen", fake_urlopen)
    lists = tmp_path / "lists"

    assert semantic_scholar_fetch.main(["citations", "2006.10685", "10.1/x", "--out", str(lists)]) == 1
    assert len(asked) == 2
    assert (lists / "citations_10.1_x.txt").read_text() == "2026-03-04  2603.00001  Newer\n"
    assert [p.name for p in lists.iterdir()] == ["citations_10.1_x.txt"]
    failed, saved = capsys.readouterr().out.splitlines()
    assert failed.startswith("FAILED citations of 2006.10685: ")
    assert saved == f"1 citations of 10.1/x: {lists / 'citations_10.1_x.txt'}"


def test_several_papers_without_a_directory_is_an_error(capsys):
    assert load_module().main(["citations", "2006.10685", "1706.03762"]) == 1
    assert "--out" in capsys.readouterr().err
