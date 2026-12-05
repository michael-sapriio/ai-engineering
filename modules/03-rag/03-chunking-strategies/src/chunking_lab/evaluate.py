"""Judge a retrieval setup by a simple, checkable question: did the text the model would see
contain the fact that answers the question?

This is answer-containment, not a full quality measure. It cannot tell whether the model would
use the fact correctly, and it needs a real golden set (sub-module 05.02) to be trusted.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

from .chunk import word_count


def normalise(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def contains_fact(text: str, fact: str) -> bool:
    return normalise(fact) in normalise(text)


@dataclass(frozen=True)
class Question:
    question: str
    fact: str
    section: str | None = None
    kind: str = ""


class _Shown(Protocol):
    @property
    def shown(self) -> str: ...


@dataclass(frozen=True)
class StrategyResult:
    name: str
    n_chunks: int
    mean_chunk_words: float
    n_questions: int
    hit_at_1: int
    hit_at_k: int
    mrr: float
    mean_context_words: float  # words handed to the model per question (the token-cost side)
    misses: tuple[str, ...]


def evaluate_retrieval(
    search: Callable[[str, int], list[_Shown]], questions: list[Question], k: int
) -> dict:
    hit1 = hitk = 0
    rr_total = 0.0
    words_total = 0
    misses: list[str] = []
    for q in questions:
        shown = [r.shown for r in search(q.question, k)]
        words_total += sum(word_count(s) for s in shown)
        rank = next((i for i, s in enumerate(shown) if contains_fact(s, q.fact)), None)
        if rank is None:
            misses.append(q.question)
            continue
        hitk += 1
        hit1 += rank == 0
        rr_total += 1.0 / (rank + 1)
    n = max(len(questions), 1)
    return {
        "hit_at_1": hit1,
        "hit_at_k": hitk,
        "mrr": rr_total / n,
        "mean_context_words": words_total / n,
        "misses": tuple(misses),
    }
