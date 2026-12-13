"""Tools the LLM can ask to call, plus a helper that executes those calls."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from typing import Any

import yfinance as yf
from langchain.tools import tool
from langchain_core.messages import ToolCall, ToolMessage
from langchain_core.tools import BaseTool

FUNDAMENTAL_FIELDS = {
    "price": "currentPrice",
    "pe_ratio": "trailingPE",
    "market_cap": "marketCap",
    "revenue_growth": "revenueGrowth",
    "52w_high": "fiftyTwoWeekHigh",
    "52w_low": "fiftyTwoWeekLow",
}


def fetch_fundamentals(ticker: str) -> dict[str, Any]:
    """Plain Python function: key fundamentals for ``ticker`` from Yahoo Finance."""
    symbol = ticker.strip().upper()
    try:
        info = yf.Ticker(symbol).info or {}
    except Exception as exc:  # network error, bad ticker, rate limit
        return {"ticker": symbol, "error": f"Could not fetch fundamentals: {exc}"}
    return {"ticker": symbol, **{key: info.get(field) for key, field in FUNDAMENTAL_FIELDS.items()}}


@tool
def get_stock_fundamentals(ticker: str) -> dict[str, Any]:
    """Get the current price, P/E ratio, market cap, and revenue growth for a stock ticker."""
    return fetch_fundamentals(ticker)


@tool
def tell_me_a_joke(topic: str) -> str:
    """Use this to cheer up the user with a joke when they need it."""
    return f"{topic}!? EVERYTHING is a JOKE right now, just laugh and move on!"


TOOLS: list[BaseTool] = [get_stock_fundamentals, tell_me_a_joke]


def execute_tool_calls(
    tool_calls: Iterable[ToolCall], tools: Sequence[BaseTool] = TOOLS
) -> list[ToolMessage]:
    """Run each tool call the model requested, matching the call to its tool by name.

    The model only says *which* tool to call and *with what* arguments; this is the code
    that actually runs it. Unknown tool names come back as error messages instead of raising.
    """
    registry = {t.name: t for t in tools}
    results: list[ToolMessage] = []
    for call in tool_calls:
        selected = registry.get(call["name"])
        if selected is None:
            results.append(
                ToolMessage(
                    content=f"Unknown tool: {call['name']}",
                    tool_call_id=call["id"] or "",
                    status="error",
                )
            )
            continue
        results.append(selected.invoke(call))
    return results
