"""Chat model factory."""

from __future__ import annotations

from langchain_groq import ChatGroq

from tool_calling_basics.config import Settings


def build_llm(settings: Settings) -> ChatGroq:
    """Return a deterministic Groq chat model with the reasoning trace hidden."""
    return ChatGroq(
        model=settings.groq_model,
        api_key=settings.groq_api_key,
        temperature=0,
        reasoning_format="hidden",
        max_retries=2,
    )
