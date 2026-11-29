"""Encoder interface, a real encoder, and an offline one for tests.

This mirrors `03-embeddings` on purpose so each sub-module stays self-contained.
If a third sub-module needs the same code, promote it to `libs/`.
"""

from __future__ import annotations

import hashlib
from typing import Protocol

import numpy as np


class Encoder(Protocol):
    def encode(self, texts: list[str]) -> np.ndarray:
        """Return an array of shape (len(texts), dim)."""
        ...


class SentenceTransformerEncoder:
    """Optional dependency: `uv pip install sentence-transformers`."""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2") -> None:
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:  # pragma: no cover - depends on local install
            raise ImportError(
                "Install the optional dependency: uv pip install sentence-transformers"
            ) from exc
        self._model = SentenceTransformer(model_name)

    def encode(self, texts: list[str]) -> np.ndarray:
        return np.asarray(self._model.encode(texts, show_progress_bar=False))


class HashingEncoder:
    """Deterministic, offline stand-in for tests. NOT semantically meaningful."""

    def __init__(self, dim: int = 8) -> None:
        self.dim = dim

    def _one(self, text: str) -> np.ndarray:
        seed = int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest()[:8], "big")
        return np.random.default_rng(seed).standard_normal(self.dim)

    def encode(self, texts: list[str]) -> np.ndarray:
        return np.stack([self._one(t) for t in texts])
