"""Stages 3 and 4: retrieve, then generate an answer grounded in what was retrieved.

Generation talks to `llm_client.LLMClient` (the shared lib), so the same code runs against a
local Ollama model, a hosted API adapter, or a fake in tests.
"""

from __future__ import annotations

from dataclasses import dataclass

from llm_client import ChatMessage, LLMClient

from .chunking import Chunk
from .encoders import Encoder
from .index import Hit, InMemoryIndex

SYSTEM_PROMPT = (
    "You answer questions using only the numbered sources provided. "
    "Cite the sources you use as [Source N]. "
    "If the sources do not contain the answer, say you could not find it in the document. "
    "Do not use outside knowledge."
)
ABSTAIN_MESSAGE = "I could not find this in the document."


class Retriever:
    def __init__(self, encoder: Encoder, index: InMemoryIndex) -> None:
        self.encoder = encoder
        self.index = index

    @classmethod
    def from_chunks(cls, chunks: list[Chunk], encoder: Encoder) -> Retriever:
        index = InMemoryIndex()
        index.add(chunks, encoder.encode([c.text for c in chunks]))
        return cls(encoder, index)

    def retrieve(self, query: str, k: int = 5) -> list[Hit]:
        return self.index.search(self.encoder.encode([query])[0], k=k)


def format_context(hits: list[Hit]) -> str:
    parts = [
        f"[Source {i}] ({h.chunk.section or 'no section'})\n{h.chunk.text}"
        for i, h in enumerate(hits, start=1)
    ]
    return "\n\n---\n\n".join(parts)


def build_messages(question: str, hits: list[Hit]) -> list[ChatMessage]:
    user = f"Sources:\n{format_context(hits)}\n\nQuestion: {question}"
    return [ChatMessage("system", SYSTEM_PROMPT), ChatMessage("user", user)]


@dataclass(frozen=True)
class RagResult:
    question: str
    answer: str
    hits: list[Hit]
    abstained: bool


def answer_question(
    question: str,
    retriever: Retriever,
    llm: LLMClient,
    top_k: int = 5,
    min_score: float | None = None,
    **llm_kwargs,
) -> RagResult:
    """Retrieve, then generate. Always returns a RagResult (never a bare string).

    `min_score` lets the pipeline refuse to answer when even the best chunk is a weak match.
    The right value depends on the embedding model and must be calibrated on real questions
    (sub-module 03.08); with `None` the gate is off and the model always sees the top-k chunks.
    """
    hits = retriever.retrieve(question, k=top_k)
    if not hits or (min_score is not None and hits[0].score < min_score):
        return RagResult(question, ABSTAIN_MESSAGE, hits, abstained=True)
    response = llm.chat(build_messages(question, hits), **llm_kwargs)
    return RagResult(question, response.text, hits, abstained=False)
