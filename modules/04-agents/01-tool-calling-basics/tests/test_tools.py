from __future__ import annotations

from conftest import FakeTicker
from langchain_core.messages import ToolMessage

from tool_calling_basics import tools
from tool_calling_basics.tools import (
    execute_tool_calls,
    fetch_fundamentals,
    get_stock_fundamentals,
    tell_me_a_joke,
)

INFO = {
    "currentPrice": 120.5,
    "trailingPE": 45.2,
    "marketCap": 3_000_000_000_000,
    "revenueGrowth": 0.6,
    "fiftyTwoWeekHigh": 150.0,
    "fiftyTwoWeekLow": 80.0,
    "unrelatedField": "ignored",
}


def test_fetch_fundamentals_maps_fields(monkeypatch):
    seen = []

    def fake_ticker(symbol):
        seen.append(symbol)
        return FakeTicker(INFO)

    monkeypatch.setattr(tools.yf, "Ticker", fake_ticker)

    result = fetch_fundamentals(" nvda ")

    assert seen == ["NVDA"]
    assert result == {
        "ticker": "NVDA",
        "price": 120.5,
        "pe_ratio": 45.2,
        "market_cap": 3_000_000_000_000,
        "revenue_growth": 0.6,
        "52w_high": 150.0,
        "52w_low": 80.0,
    }


def test_fetch_fundamentals_reports_errors(monkeypatch):
    def boom(symbol):
        raise ConnectionError("offline")

    monkeypatch.setattr(tools.yf, "Ticker", boom)

    result = fetch_fundamentals("NVDA")

    assert "offline" in result["error"]


def test_tools_expose_schema_to_the_llm():
    assert get_stock_fundamentals.name == "get_stock_fundamentals"
    assert "P/E ratio" in get_stock_fundamentals.description
    assert set(get_stock_fundamentals.args) == {"ticker"}
    assert set(tell_me_a_joke.args) == {"topic"}


def test_execute_tool_calls_dispatches_by_name(monkeypatch):
    monkeypatch.setattr(tools.yf, "Ticker", lambda symbol: FakeTicker(INFO))
    calls = [
        {
            "name": "tell_me_a_joke",
            "args": {"topic": "Markets"},
            "id": "call_1",
            "type": "tool_call",
        },
        {
            "name": "get_stock_fundamentals",
            "args": {"ticker": "NVDA"},
            "id": "call_2",
            "type": "tool_call",
        },
    ]

    results = execute_tool_calls(calls)

    assert [r.tool_call_id for r in results] == ["call_1", "call_2"]
    assert results[0].content.startswith("Markets!?")
    assert "120.5" in results[1].content


def test_execute_tool_calls_handles_unknown_tool():
    calls = [{"name": "no_such_tool", "args": {}, "id": "call_9", "type": "tool_call"}]

    [result] = execute_tool_calls(calls)

    assert isinstance(result, ToolMessage)
    assert result.status == "error"
    assert "no_such_tool" in result.content
