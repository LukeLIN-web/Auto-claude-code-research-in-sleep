"""Tests for tools/verify_papers.py transient-failure handling.

export.arxiv.org returns 406 Not Acceptable intermittently, while a missing ID
is a plain 200 with zero results. Classifying 406 as a permanent 4xx made
`_verify_arxiv_batch_with_retry` mark every ID in the batch — including papers
that really exist — as "unverified", i.e. a false fabrication signal.
"""

import importlib.util
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "tools" / "verify_papers.py"

REAL_ID = "1706.03762"
MISSING_ID = "2609.99999"

FOUND_FEED = (
    "<feed><entry><id>http://arxiv.org/abs/1706.03762v7</id></entry></feed>"
)
EMPTY_FEED = "<feed><opensearch:totalResults>0</opensearch:totalResults></feed>"


def load_module():
    spec = importlib.util.spec_from_file_location("verify_papers", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    # Register before exec: the module's dataclasses resolve their annotations
    # through sys.modules (same pattern as test_review_gate.py).
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _patch_http_get(monkeypatch, mod, responses):
    """Each call to http_get pops one (status, body) pair from `responses`."""
    queue = list(responses)
    calls = {"n": 0}

    def fake_http_get(url, headers=None, timeout=30):
        calls["n"] += 1
        return queue.pop(0)

    monkeypatch.setattr(mod, "http_get", fake_http_get)
    monkeypatch.setattr(mod.time, "sleep", lambda _s: None)
    return calls


# ---- is_transient ---------------------------------------------------------

def test_is_transient_covers_arxiv_rate_limit_codes():
    mod = load_module()

    assert mod.is_transient(406)  # intermittent on export.arxiv.org
    assert mod.is_transient(408)
    assert mod.is_transient(429)
    assert mod.is_transient(503)
    assert mod.is_transient(-1)  # network failure


def test_is_transient_excludes_real_client_errors():
    mod = load_module()

    assert not mod.is_transient(200)
    assert not mod.is_transient(400)
    assert not mod.is_transient(404)


# ---- batch verification --------------------------------------------------

def test_batch_retries_on_406_then_verifies(monkeypatch):
    mod = load_module()
    calls = _patch_http_get(
        monkeypatch, mod, [(406, None), (406, None), (200, FOUND_FEED)]
    )

    result = mod._verify_arxiv_batch_with_retry([REAL_ID, MISSING_ID])

    assert calls["n"] == 3
    assert result == {REAL_ID: "verified", MISSING_ID: "unverified"}


def test_missing_id_is_unverified_on_a_clean_200(monkeypatch):
    """A nonexistent ID is 200 + zero results, not an HTTP error."""
    mod = load_module()
    _patch_http_get(monkeypatch, mod, [(200, EMPTY_FEED)])

    result = mod._verify_arxiv_batch_with_retry([MISSING_ID])

    assert result == {MISSING_ID: "unverified"}


def test_persistent_406_reports_pending_not_unverified(monkeypatch):
    """Exhausted retries must not claim a real paper does not exist."""
    mod = load_module()
    _patch_http_get(monkeypatch, mod, [(406, None)] * 3)

    result = mod._verify_arxiv_batch_with_retry([REAL_ID])

    assert result == {REAL_ID: "verify_pending"}


def test_non_transient_4xx_still_short_circuits(monkeypatch):
    """A malformed query (400) is permanent — no retries."""
    mod = load_module()
    calls = _patch_http_get(monkeypatch, mod, [(400, None)])

    result = mod._verify_arxiv_batch_with_retry([REAL_ID])

    assert calls["n"] == 1
    assert result == {REAL_ID: "unverified"}


# ── refusals, the curl transport, and the pending cache ─────────────────────

def _counting_http_get(monkeypatch, mod, status, body=None):
    calls = {"n": 0}

    def fake_http_get(url, headers=None, timeout=30):
        calls["n"] += 1
        return status, body

    monkeypatch.setattr(mod, "http_get", fake_http_get)
    monkeypatch.setattr(mod.time, "sleep", lambda _s: None)
    return calls


def test_persistent_406_does_not_split_the_batch(monkeypatch):
    """arXiv refusing the client answers every sub-batch the same way."""
    mod = load_module()
    calls = _counting_http_get(monkeypatch, mod, 406)
    batch = [f"2401.{i:05d}" for i in range(40)]

    out = mod._verify_arxiv_batch_with_retry(batch)

    assert calls["n"] == 3
    assert set(out.values()) == {"verify_pending"}


def test_refusals_are_pending_in_every_layer(monkeypatch):
    mod = load_module()
    for status in (401, 403):
        _counting_http_get(monkeypatch, mod, status)
        assert set(mod._verify_arxiv_batch_with_retry(["1706.03762"]).values()) == {"verify_pending"}
        assert mod.verify_doi("10.1000/x", "a@b.c") == "verify_pending"
        assert mod.verify_title_s2("Attention Is All You Need", 0.7) == ("verify_pending", None)


def test_http_get_rescues_406_through_curl(monkeypatch):
    import urllib.error
    from io import BytesIO
    mod = load_module()

    def refuse(req, timeout=30):
        raise urllib.error.HTTPError(url="http://x/", code=406, msg="Not Acceptable", hdrs=None, fp=BytesIO(b""))

    monkeypatch.setattr(mod.urllib.request, "urlopen", refuse)
    monkeypatch.setattr(mod, "_curl_get", lambda url, headers, timeout: b"<feed/>")
    assert mod.http_get("https://export.arxiv.org/api/query?id_list=1") == (200, "<feed/>")

    monkeypatch.setattr(mod, "_curl_get", lambda url, headers, timeout: None)
    assert mod.http_get("https://export.arxiv.org/api/query?id_list=1") == (406, None)


def test_cached_pending_is_asked_again(monkeypatch):
    """A verify_pending written during an outage must not answer for the next 30 days."""
    mod = load_module()
    feed = "<feed><entry><id>http://arxiv.org/abs/1706.03762v7</id></entry></feed>"
    calls = _counting_http_get(monkeypatch, mod, 200, feed)
    cache = {"arxiv:1706.03762": {"status": "verify_pending", "reason": "arxiv_verify_pending", "ts": 0}}
    paper = mod.PaperInput(id="p1", arxiv_id="1706.03762")

    (result,) = mod.verify_papers([paper], arxiv_batch_size=40, fuzzy_threshold=0.6,
                                  user_email="a@b.c", cache=cache)

    assert calls["n"] == 1
    assert result.status == "verified"
    assert cache["arxiv:1706.03762"]["status"] == "verified"


# ---- arXiv v1 date --------------------------------------------------------

DATED_FEED = (
    "<feed><updated>2026-10-22T21:54:57Z</updated>"
    "<entry><id>http://arxiv.org/abs/1706.03762v7</id>"
    "<updated>2023-08-02T00:41:18Z</updated>"
    "<published>2017-06-12T17:57:34Z</published></entry></feed>"
)


def test_verified_arxiv_paper_carries_its_v1_date(monkeypatch):
    """`published` is v1's day even when the entry shows v7; `updated` is not it."""
    mod = load_module()
    _counting_http_get(monkeypatch, mod, 200, DATED_FEED)
    cache = {}
    papers = [mod.PaperInput(id="p1", arxiv_id="1706.03762v3"),
              mod.PaperInput(id="p2", arxiv_id=MISSING_ID)]

    found, missing = mod.verify_papers(papers, arxiv_batch_size=40, fuzzy_threshold=0.6,
                                       user_email="a@b.c", cache=cache)

    assert (found.status, found.arxiv_v1_date) == ("verified", "2017-06-12")
    assert (missing.status, missing.arxiv_v1_date) == ("unverified", None)
    assert cache["arxiv:1706.03762"]["arxiv_v1_date"] == "2017-06-12"


def test_cached_arxiv_hit_without_a_date_is_asked_again(monkeypatch):
    """A hit cached before dates were recorded must not hide the date for 30 days."""
    mod = load_module()
    calls = _counting_http_get(monkeypatch, mod, 200, DATED_FEED)
    cache = {"arxiv:1706.03762": {"status": "verified", "method": "arxiv", "ts": 0,
                                  "identifiers": {"arxiv_id": "1706.03762"}}}
    paper = mod.PaperInput(id="p1", arxiv_id="1706.03762")

    (result,) = mod.verify_papers([paper], arxiv_batch_size=40, fuzzy_threshold=0.6,
                                  user_email="a@b.c", cache=cache)
    (again,) = mod.verify_papers([paper], arxiv_batch_size=40, fuzzy_threshold=0.6,
                                 user_email="a@b.c", cache=cache)

    assert calls["n"] == 1
    assert result.arxiv_v1_date == again.arxiv_v1_date == "2017-06-12"


# ── matching returned entries to requested IDs ──────────────────────────

def test_truncated_id_is_not_verified_by_its_longer_sibling(monkeypatch):
    """`2501.1234` is a strict prefix of `2501.12345`; the feed entry for the
    real 5-digit paper must not vouch for the (nonexistent) 4-digit one."""
    mod = load_module()
    feed = "<feed><entry><id>http://arxiv.org/abs/2501.12345v1</id></entry></feed>"
    _patch_http_get(monkeypatch, mod, [(200, feed)])

    result = mod._verify_arxiv_batch_with_retry(["2501.1234", "2501.12345"])

    assert result == {"2501.1234": "unverified", "2501.12345": "verified"}


def test_returned_entry_matches_versioned_and_legacy_ids(monkeypatch):
    mod = load_module()
    feed = (
        "<feed>"
        "<entry><id>http://arxiv.org/abs/1706.03762v7</id></entry>"
        "<entry><id>http://arxiv.org/abs/cs/0601001v1</id></entry>"
        "<entry><id>http://arxiv.org/abs/2501.12345</id></entry>"
        "</feed>"
    )
    _patch_http_get(monkeypatch, mod, [(200, feed)])

    result = mod._verify_arxiv_batch_with_retry(["1706.03762v5", "cs/0601001", "2501.12345"])

    assert result == {"1706.03762v5": "verified", "cs/0601001": "verified", "2501.12345": "verified"}


# ---- --brief ---------------------------------------------------------------

TITLED_FEED = DATED_FEED.replace("<published>", "<title>Attention Is\n  All You Need &amp; More</title><published>")


def _run_main(monkeypatch, mod, capsys, *args):
    monkeypatch.setattr("sys.argv", ["verify_papers.py", *args])
    assert mod.main() == 0
    return capsys.readouterr().out


def test_brief_prints_one_line_per_paper(monkeypatch, capsys, tmp_path):
    mod = load_module()
    calls = _counting_http_get(monkeypatch, mod, 200, TITLED_FEED)
    args = ["--arxiv-ids", f"1706.03762v3,{MISSING_ID}", "--cache-dir", str(tmp_path)]
    expected = [
        "1706.03762  verified        2017-06-12  Attention Is All You Need & More",
        f"{MISSING_ID}  unverified      -           -",
    ]

    assert _run_main(monkeypatch, mod, capsys, "--brief", *args).splitlines() == expected
    assert _run_main(monkeypatch, mod, capsys, "--brief", *args).splitlines() == expected  # from the cache
    assert calls["n"] == 1


def test_brief_falls_back_to_the_title_it_was_given(monkeypatch, capsys, tmp_path):
    mod = load_module()
    _counting_http_get(monkeypatch, mod, 200, '{"data": []}')
    titles = tmp_path / "titles.txt"
    titles.write_text("A Paper Nobody Wrote\n")

    out = _run_main(monkeypatch, mod, capsys, "--brief", "--titles-file", str(titles), "--no-cache")

    assert out == "-           unverified      -           A Paper Nobody Wrote\n"


def test_the_json_is_the_same_with_and_without_brief(monkeypatch, capsys, tmp_path):
    """--brief changes what is printed; the JSON keeps its documented fields, without the title."""
    mod = load_module()
    _counting_http_get(monkeypatch, mod, 200, TITLED_FEED)
    saved = tmp_path / "verified.json"

    printed = _run_main(monkeypatch, mod, capsys, "--arxiv-ids", REAL_ID, "--no-cache")
    _run_main(monkeypatch, mod, capsys, "--arxiv-ids", REAL_ID, "--no-cache", "--brief", "--output", str(saved))

    assert json.loads(printed) == json.loads(saved.read_text())
    assert json.loads(printed)["papers"] == [{
        "id": "arxiv-0", "status": "verified", "method": "arxiv", "confidence": "high", "reason": None,
        "identifiers": {"arxiv_id": REAL_ID}, "arxiv_v1_date": "2017-06-12",
    }]


def test_the_fallback_sources_give_the_title_too(monkeypatch):
    mod = load_module()
    alphaxiv = json.dumps({"sourceId": REAL_ID, "sourceName": "arXiv", "title": "Attention Is All You Need",
                           "firstPublicationDate": 1497315454000})
    page = (f'<meta name="citation_title" content="Attention Is All You Need"/>'
            f'<meta name="citation_date" content="2017/06/12"/><meta name="citation_arxiv_id" content="{REAL_ID}"/>')
    for ask, body, day in ((mod.verify_arxiv_alphaxiv, alphaxiv, "2017-06-13"), (mod.verify_arxiv_abs_page, page, "2017-06-12")):
        facts = {}
        _counting_http_get(monkeypatch, mod, 200, body)
        assert ask(REAL_ID, facts)
        assert facts == {REAL_ID: {"arxiv_v1_date": day, "title": "Attention Is All You Need"}}
