"""Groq chat model through LangChain. Needs `langchain-groq`."""

from __future__ import annotations

from langchain_groq import ChatGroq

from .settings import Settings


def build_llm(settings: Settings) -> ChatGroq:
    """A deterministic Groq chat model with the reasoning trace hidden."""
    return ChatGroq(
        model=settings.groq_model,
        api_key=settings.groq_api_key,
        temperature=0,
        reasoning_format="hidden",
        max_retries=2,
    )
