"""The four research functions behind FinBot's tools, with no framework involved.

Each data source is passed in (a ticker factory, a Wikipedia client, an HTTP `get`), and the real
library is imported only when nothing is passed. That keeps every function testable offline.
Every function returns text or a dict and never raises: a failed source becomes a short message
the agent can report, instead of an exception that ends the agent loop.
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Mapping, Sequence
from typing import Any

log = logging.getLogger(__name__)

SERPAPI_ENDPOINT = "https://serpapi.com/search"
REQUEST_TIMEOUT_SECONDS = 20
MAX_ITEMS = 5
WIKI_RESULTS = 3
WIKI_SUMMARY_CHARS = 1000

FUNDAMENTAL_FIELDS = {
    "price": "currentPrice",
    "pe_ratio": "trailingPE",
    "market_cap": "marketCap",
    "revenue_growth": "revenueGrowth",
    "52w_high": "fiftyTwoWeekHigh",
    "52w_low": "fiftyTwoWeekLow",
}

TickerFactory = Callable[[str], Any]  # anything with `.info` and `.news`, like `yfinance.Ticker`
HttpGet = Callable[..., Any]  # like `requests.get`


def _yahoo(ticker_factory: TickerFactory | None) -> TickerFactory:
    if ticker_factory is not None:
        return ticker_factory
    import yfinance

    return yfinance.Ticker


def normalise_ticker(ticker: str) -> str:
    return ticker.strip().upper()


# --- Fundamentals ---------------------------------------------------------------------------


def fetch_fundamentals(ticker: str, ticker_factory: TickerFactory | None = None) -> dict[str, Any]:
    symbol = normalise_ticker(ticker)
    try:
        info = _yahoo(ticker_factory)(symbol).info or {}
    except Exception as exc:  # network error, unknown ticker, rate limit
        log.debug("fundamentals failed for %s", symbol, exc_info=True)
        return {"ticker": symbol, "error": f"Could not fetch fundamentals: {exc}"}
    return {"ticker": symbol, **{key: info.get(field) for key, field in FUNDAMENTAL_FIELDS.items()}}


# --- Yahoo Finance news ---------------------------------------------------------------------


def format_yahoo_item(item: Mapping[str, Any]) -> list[str]:
    """One headline. Current yfinance nests fields under `content`; older versions are flat."""
    content = item.get("content", item)
    title = content.get("title") or "(no title)"

    provider = content.get("provider")
    publisher = provider.get("displayName") if isinstance(provider, dict) else provider
    publisher = publisher or item.get("publisher") or "unknown source"

    canonical = content.get("canonicalUrl")
    url = canonical.get("url") if isinstance(canonical, dict) else canonical
    url = url or item.get("link")

    published = content.get("pubDate")
    lines = [f"- {title} ({publisher}{', ' + published if published else ''})"]
    if url:
        lines.append(f"  {url}")
    return lines


def fetch_stock_news(ticker: str, ticker_factory: TickerFactory | None = None) -> str:
    symbol = normalise_ticker(ticker)
    try:
        items = _yahoo(ticker_factory)(symbol).news or []
    except Exception as exc:
        log.debug("Yahoo news failed for %s", symbol, exc_info=True)
        return f"Could not fetch news for {symbol}: {exc}"
    if not items:
        return f"No recent Yahoo Finance news for {symbol}."
    return "\n".join(line for item in items[:MAX_ITEMS] for line in format_yahoo_item(item))


# --- Wikipedia ------------------------------------------------------------------------------


def search_wikipedia(query: str, wiki: Any = None) -> str:
    """Summaries of the top matches. `wiki` is the `wikipedia` module or a stand-in for it."""
    if wiki is None:
        import wikipedia as wiki
    try:
        titles = wiki.search(query, results=WIKI_RESULTS)
    except Exception as exc:
        log.debug("Wikipedia search failed for %r", query, exc_info=True)
        return f"Wikipedia search failed: {exc}"
    if not titles:
        return f"No Wikipedia article found for {query!r}."

    summaries = []
    for title in titles:
        try:
            page = wiki.page(title, auto_suggest=False)
        except wiki.DisambiguationError as exc:
            options = ", ".join(exc.options[:5])
            summaries.append(f"Page: {title}\n(ambiguous - options include {options})")
            continue
        except Exception:
            log.debug("skipping unreadable Wikipedia page %r", title, exc_info=True)
        else:
            summaries.append(f"Page: {page.title}\n{page.summary[:WIKI_SUMMARY_CHARS]}")

    if not summaries:
        return f"No readable Wikipedia article for {query!r}."
    return "\n\n".join(summaries)


# --- Google News through SerpAPI ------------------------------------------------------------


def format_news_results(results: Sequence[Mapping[str, Any]]) -> str:
    lines = []
    for item in results[:MAX_ITEMS]:
        source = item.get("source")
        if isinstance(source, dict):
            source = source.get("name")
        lines.append(f"- {item.get('title') or '(no title)'} ({source or 'unknown source'})")
        if item.get("date"):
            lines.append(f"  {item['date']}")
        if item.get("link"):
            lines.append(f"  {item['link']}")
    return "\n".join(lines)


def search_google_news(query: str, api_key: str | None, http_get: HttpGet | None = None) -> str:
    """Google News from the last 24 hours. Without an API key, no request is made."""
    if not api_key:
        return "News search unavailable: SERPAPI_API_KEY is not set."
    if http_get is None:
        import requests

        http_get = requests.get

    params = {
        "q": query,
        "engine": "google",
        "tbm": "nws",  # Google News vertical
        "tbs": "qdr:d",  # past 24 hours
        "api_key": api_key,
    }
    try:
        # A timeout means a slow source cannot hang the agent loop.
        response = http_get(SERPAPI_ENDPOINT, params=params, timeout=REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()
    except Exception as exc:
        log.debug("SerpAPI request failed for %r", query, exc_info=True)
        return f"News search failed: {exc}"
    try:
        results = response.json().get("news_results", [])
    except ValueError:
        return "News search failed: SerpAPI returned a non-JSON response."

    if not results:
        return f"No news found for {query!r} in the last 24 hours."
    return format_news_results(results)
