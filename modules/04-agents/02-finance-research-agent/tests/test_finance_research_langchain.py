"""LangChain wiring. Skipped when `langchain` is not installed in the environment."""

import importlib
from datetime import date

import pytest

pytest.importorskip("langchain")
fake_models = importlib.import_module("langchain_core.language_models.fake_chat_models")
messages = importlib.import_module("langchain_core.messages")
lc_tools = importlib.import_module("finance_research_agent.lc_tools")
agent_mod = importlib.import_module("finance_research_agent.agent")
research = importlib.import_module("finance_research_agent.research")


class ScriptedModel(fake_models.GenericFakeChatModel):
    """Replays fixed replies, records what it was sent, and accepts `bind_tools`."""

    seen: list | None = None  # set per instance by scripted()

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, input_messages, *args, **kwargs):
        self.seen.append(list(input_messages))
        return super()._generate(input_messages, *args, **kwargs)


def scripted(*replies):
    return ScriptedModel(messages=iter(replies), seen=[])


@pytest.fixture
def offline_sources(monkeypatch):
    monkeypatch.setattr(
        research, "fetch_fundamentals", lambda t: {"ticker": t.upper(), "price": 1.0}
    )
    monkeypatch.setattr(research, "fetch_stock_news", lambda t: f"- {t} headline (Reuters)")


def test_tool_names_match_the_original_notebook():
    assert [t.name for t in lc_tools.TOOLS] == [
        "get_stock_fundamentals",
        "get_stock_news",
        "search_wikipedia",
        "search_news",
    ]


def test_news_tool_reads_the_serpapi_key_at_call_time(monkeypatch):
    monkeypatch.delenv("SERPAPI_API_KEY", raising=False)
    assert "not set" in lc_tools.search_news.invoke({"query": "NVDA"})


def test_agent_runs_tools_then_answers(offline_sources):
    calls = [
        {"name": "get_stock_fundamentals", "args": {"ticker": "NVDA"}, "id": "c1"},
        {"name": "get_stock_news", "args": {"ticker": "NVDA"}, "id": "c2"},
    ]
    model = scripted(
        messages.AIMessage(content="", tool_calls=calls),
        messages.AIMessage(content="**NVDA — Analyst Brief**"),
    )
    agent = agent_mod.build_finance_agent(model, today=date(2026, 12, 15))
    result = agent.invoke({"messages": [{"role": "user", "content": "Brief on NVDA"}]})

    tool_messages = [m for m in result["messages"] if isinstance(m, messages.ToolMessage)]
    assert {m.name for m in tool_messages} == {"get_stock_fundamentals", "get_stock_news"}
    assert result["messages"][-1].content == "**NVDA — Analyst Brief**"
    system = model.seen[0][0]
    assert isinstance(system, messages.SystemMessage) and "2026-12-15" in system.content


def test_without_memory_a_follow_up_starts_from_scratch():
    model = scripted(messages.AIMessage(content="first"), messages.AIMessage(content="second"))
    agent = agent_mod.build_finance_agent(model)
    agent_mod.ask(agent, "Brief on NVDA")
    assert agent_mod.ask(agent, "Now compare it with AMD") == "second"
    # The second call sent only the system prompt and the new question: NVDA was forgotten.
    assert [m.content for m in model.seen[1][1:]] == ["Now compare it with AMD"]
