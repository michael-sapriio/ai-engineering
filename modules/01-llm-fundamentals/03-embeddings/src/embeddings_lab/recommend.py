"""A tiny content-based recommender: items are described by text and compared by embedding.

Refactored from the notebook version, which relied on module-level globals
(`titles`, `embeddings`, `embedder`). Here all state is passed in explicitly,
so the class can be tested without a model.
"""

from __future__ import annotations

from .encoder import Encoder
from .similarity import top_k


class Recommender:
    def __init__(self, items: dict[str, str], encoder: Encoder) -> None:
        if not items:
            raise ValueError("items must not be empty")
        self.titles = list(items)
        self.vectors = encoder.encode(list(items.values()))

    def recommend(self, title: str, k: int = 3) -> list[tuple[str, float]]:
        if title not in self.titles:
            raise KeyError(f"unknown title: {title!r}")
        idx = self.titles.index(title)
        hits = top_k(self.vectors[idx], self.vectors, k=k, exclude=idx)
        return [(self.titles[i], round(score, 3)) for i, score in hits]
