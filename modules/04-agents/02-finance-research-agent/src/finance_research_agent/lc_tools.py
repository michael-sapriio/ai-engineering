"""The research functions as LangChain tools. Needs `langchain`, plus the data libraries
(`yfinance`, `wikipedia`, `requests`) when the tools actually run.

The docstrings are what the model reads when deciding which tool to call.
"""

from __future__ import annotations

import os
from typing import Any

from langchain.tools import tool

from . import research


@tool
def get_stock_fundamentals(ticker: str) -> dict[str, Any]:
    """Get the current price, P/E ratio, market cap, and revenue growth for a stock ticker."""
    return research.fetch_fundamentals(ticker)


@tool
def get_stock_news(ticker: str) -> str:
    """Get recent Yahoo Finance news headlines for a stock ticker (e.g. NVDA, AMD)."""
    return research.fetch_stock_news(ticker)


@tool
def search_wikipedia(query: str) -> str:
    """Look up background information on a company, person, or concept on Wikipedia."""
    return research.search_wikipedia(query)


@tool
def search_news(query: str) -> str:
    """Search the last 24 hours of Google News for a query. Returns headlines with URLs."""
    return research.search_google_news(query, os.environ.get("SERPAPI_API_KEY"))


TOOLS = [get_stock_fundamentals, get_stock_news, search_wikipedia, search_news]
