from __future__ import annotations

import time

import httpx

from .base import ChatMessage, LLMResponse


class OllamaClient:
    """Local-first client. No GPU or API key required beyond a running Ollama server."""

    def __init__(
        self,
        model: str = "llama3.1:8b",
        base_url: str = "http://localhost:11434",
        timeout: float = 120.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.model = model
        self._client = httpx.Client(base_url=base_url, timeout=timeout, transport=transport)

    def chat(self, messages: list[ChatMessage], **kwargs) -> LLMResponse:
        payload = {
            "model": self.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "stream": False,
            "options": kwargs,
        }
        start = time.perf_counter()
        r = self._client.post("/api/chat", json=payload)
        r.raise_for_status()
        data = r.json()
        return LLMResponse(
            text=data["message"]["content"],
            model=self.model,
            latency_s=time.perf_counter() - start,
            prompt_tokens=data.get("prompt_eval_count"),
            completion_tokens=data.get("eval_count"),
        )
