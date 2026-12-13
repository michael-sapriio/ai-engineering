"""Runs the real ``create_agent`` loop offline with a scripted model."""

from __future__ import annotations

from conftest import FakeTicker, FakeToolChatModel
from langchain.agents import create_agent
from langchain_core.messages import AIMessage, ToolMessage

from tool_calling_basics import tools
from tool_calling_basics.tools import TOOLS


def test_agent_calls_tool_then_answers(monkeypatch):
    monkeypatch.setattr(tools.yf, "Ticker", lambda symbol: FakeTicker({"currentPrice": 99.0}))
    model = FakeToolChatModel(
        messages=iter(
            [
                AIMessage(
                    content="",
                    tool_calls=[
                        {"name": "get_stock_fundamentals", "args": {"ticker": "NVDA"}, "id": "c1"}
                    ],
                ),
                AIMessage(content="NVDA trades at 99.0."),
            ]
        )
    )
    agent = create_agent(model=model, tools=TOOLS, system_prompt="Use tools.")

    result = agent.invoke({"messages": [{"role": "user", "content": "How is Nvidia doing?"}]})

    tool_messages = [m for m in result["messages"] if isinstance(m, ToolMessage)]
    assert len(tool_messages) == 1
    assert "99.0" in tool_messages[0].content
    assert result["messages"][-1].content == "NVDA trades at 99.0."
