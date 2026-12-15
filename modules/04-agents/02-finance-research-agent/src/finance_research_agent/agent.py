"""FinBot: a tool-calling agent with no memory between calls. Needs `langchain`."""

from __future__ import annotations

from datetime import date

from langchain.agents import create_agent

from .lc_tools import TOOLS
from .prompts import build_system_prompt


def build_finance_agent(llm, tools=TOOLS, today: date | None = None):
    return create_agent(model=llm, tools=list(tools), system_prompt=build_system_prompt(today))


def ask(agent, question: str) -> str:
    """Send one message and return the final answer. Each call starts from a blank slate."""
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    return result["messages"][-1].content
