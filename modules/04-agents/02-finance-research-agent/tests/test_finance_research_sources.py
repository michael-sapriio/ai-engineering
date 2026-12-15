from types import SimpleNamespace

from finance_research_agent import (
    MAX_ITEMS,
    REQUEST_TIMEOUT_SECONDS,
    WIKI_SUMMARY_CHARS,
    fetch_fundamentals,
    fetch_stock_news,
    search_google_news,
    search_wikipedia,
)


class FakeTicker:
    def __init__(self, info=None, news=None):
        self.info = info or {}
        self.news = news or []


def ticker_factory(**data):
    return lambda symbol: FakeTicker(**data)


def offline(*args, **kwargs):
    raise ConnectionError("offline")


# --- Fundamentals ---------------------------------------------------------------------------


def test_fundamentals_maps_fields_and_normalises_ticker():
    info = {"currentPrice": 10.0, "trailingPE": 20.0, "marketCap": 5}
    result = fetch_fundamentals(" amd ", ticker_factory=ticker_factory(info=info))
    assert result["ticker"] == "AMD"
    assert (result["price"], result["pe_ratio"], result["market_cap"]) == (10.0, 20.0, 5)
    assert result["revenue_growth"] is None


def test_fundamentals_error_is_returned_not_raised():
    assert "offline" in fetch_fundamentals("AMD", ticker_factory=offline)["error"]


# --- Yahoo news -----------------------------------------------------------------------------


def test_news_handles_nested_and_flat_item_shapes():
    news = [
        {
            "content": {
                "title": "Nested headline",
                "provider": {"displayName": "Reuters"},
                "canonicalUrl": {"url": "https://example.com/a"},
                "pubDate": "2026-12-01",
            }
        },
        {"title": "Flat headline", "publisher": "Bloomberg", "link": "https://example.com/b"},
    ]
    text = fetch_stock_news("NVDA", ticker_factory=ticker_factory(news=news))
    assert "- Nested headline (Reuters, 2026-12-01)\n  https://example.com/a" in text
    assert "- Flat headline (Bloomberg)\n  https://example.com/b" in text


def test_news_is_capped_and_empty_or_failed_sources_are_reported():
    many = [{"title": f"h{i}"} for i in range(10)]
    text = fetch_stock_news("NVDA", ticker_factory=ticker_factory(news=many))
    assert text.count("- h") == MAX_ITEMS
    assert "No recent" in fetch_stock_news("NVDA", ticker_factory=ticker_factory())
    assert "offline" in fetch_stock_news("NVDA", ticker_factory=offline)


# --- Wikipedia ------------------------------------------------------------------------------


class Ambiguous(Exception):
    def __init__(self, options):
        super().__init__("ambiguous")
        self.options = options


def fake_wiki(titles, pages):
    def page(title, auto_suggest):
        result = pages[title]
        if isinstance(result, Exception):
            raise result
        return result

    return SimpleNamespace(
        search=lambda query, results: titles, page=page, DisambiguationError=Ambiguous
    )


def test_wikipedia_truncates_summaries_and_lists_disambiguation_options():
    wiki = fake_wiki(
        ["Nvidia", "Jensen", "Gone"],
        {
            "Nvidia": SimpleNamespace(title="Nvidia", summary="x" * 5000),
            "Jensen": Ambiguous(["Jensen Huang", "Jensen (name)"]),
            "Gone": KeyError("missing page"),
        },
    )
    text = search_wikipedia("Nvidia", wiki=wiki)
    assert "Page: Nvidia\n" + "x" * WIKI_SUMMARY_CHARS in text
    assert "x" * (WIKI_SUMMARY_CHARS + 1) not in text
    assert "ambiguous - options include Jensen Huang" in text
    assert "Gone" not in text


def test_wikipedia_no_results_and_unreadable_results():
    assert "No Wikipedia article" in search_wikipedia("zzz", wiki=fake_wiki([], {}))
    unreadable = fake_wiki(["Gone"], {"Gone": KeyError("missing")})
    assert "No readable Wikipedia article" in search_wikipedia("zzz", wiki=unreadable)


# --- Google News ----------------------------------------------------------------------------


class FakeResponse:
    def __init__(self, payload=None, status_error=None):
        self.payload = payload
        self.status_error = status_error

    def raise_for_status(self):
        if self.status_error:
            raise self.status_error

    def json(self):
        if isinstance(self.payload, Exception):
            raise self.payload
        return self.payload


def test_google_news_without_key_makes_no_request():
    def must_not_run(*args, **kwargs):
        raise AssertionError("no request expected")

    for key in (None, ""):
        result = search_google_news("NVDA", key, http_get=must_not_run)
        assert "SERPAPI_API_KEY is not set" in result


def test_google_news_formats_results_and_sends_a_timeout():
    seen = {}

    def http_get(url, params, timeout):
        seen.update(params=params, timeout=timeout)
        item = {"title": "Chip rally", "source": {"name": "CNBC"}, "date": "2h ago", "link": "u"}
        return FakeResponse({"news_results": [item]})

    text = search_google_news("NVDA", "serp_key", http_get=http_get)
    assert text == "- Chip rally (CNBC)\n  2h ago\n  u"
    assert seen["params"]["tbm"] == "nws" and seen["params"]["api_key"] == "serp_key"
    assert seen["timeout"] == REQUEST_TIMEOUT_SECONDS


def test_google_news_failures_become_messages():
    http_error = FakeResponse({}, status_error=RuntimeError("401 Unauthorized"))
    assert "401" in search_google_news("NVDA", "k", http_get=lambda *a, **k: http_error)
    assert "offline" in search_google_news("NVDA", "k", http_get=offline)
    bad_json = FakeResponse(ValueError("not json"))
    assert "non-JSON" in search_google_news("NVDA", "k", http_get=lambda *a, **k: bad_json)
    empty = FakeResponse({"news_results": []})
    assert "No news found" in search_google_news("NVDA", "k", http_get=lambda *a, **k: empty)
