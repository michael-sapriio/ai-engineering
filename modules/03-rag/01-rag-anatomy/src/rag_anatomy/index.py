"""Stage 2: store chunk vectors and find the nearest ones.

A plain numpy index keeps the stages visible. It has the same shape as a vector database
(`add`, `search`), so the Qdrant store from sub-module 03.04 can replace it.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .chunking import Chunk


@dataclass(frozen=True)
class Hit:
    score: float
    chunk: Chunk


def _unit(x: np.ndarray) -> np.ndarray:
    x = np.atleast_2d(np.asarray(x, dtype=float))
    return x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12)


class InMemoryIndex:
    def __init__(self) -> None:
        self._chunks: list[Chunk] = []
        self._matrix: np.ndarray | None = None

    def __len__(self) -> int:
        return len(self._chunks)

    def add(self, chunks: list[Chunk], vectors: np.ndarray) -> None:
        if len(chunks) != len(vectors):
            raise ValueError(f"{len(chunks)} chunks but {len(vectors)} vectors")
        if not chunks:
            return
        block = _unit(vectors)
        self._matrix = block if self._matrix is None else np.vstack([self._matrix, block])
        self._chunks.extend(chunks)

    def search(self, vector: np.ndarray, k: int = 5) -> list[Hit]:
        if self._matrix is None or k < 1:
            return []
        scores = self._matrix @ _unit(vector)[0]
        order = np.argsort(-scores, kind="stable")[:k]
        return [Hit(score=float(scores[i]), chunk=self._chunks[i]) for i in order]
