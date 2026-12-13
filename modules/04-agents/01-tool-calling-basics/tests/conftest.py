from __future__ import annotations

from typing import Any

import pytest
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel


class FakeToolChatModel(GenericFakeChatModel):
    """Scripted chat model that accepts ``bind_tools`` so it can drive a real agent loop."""

    def bind_tools(self, tools: Any, **kwargs: Any) -> FakeToolChatModel:
        return self


@pytest.fixture
def clean_env(monkeypatch: pytest.MonkeyPatch) -> pytest.MonkeyPatch:
    """Remove settings from the environment so tests never read a developer's real keys."""
    for name in ("GROQ_API_KEY", "GROQ_MODEL"):
        monkeypatch.delenv(name, raising=False)
    return monkeypatch


class FakeTicker:
    def __init__(self, info: dict[str, Any]) -> None:
        self.info = info
