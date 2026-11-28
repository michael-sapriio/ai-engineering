"""Encoder interface plus a real and an offline implementation.

Everything downstream codes against `Encoder`, so tests and CI never need to
download a model. The real run uses `SentenceTransformerEncoder` on your machine.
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
    """Thin wrapper over sentence-transformers (optional dependency).

    `prefix` exists because some model families (e.g. E5) expect text such as
    "query: " or "passage: " in front of the input. Forgetting it degrades quality
    silently, so it is an explicit argument rather than something you remember.
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2", prefix: str = "") -> None:
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:  # pragma: no cover - depends on local install
            raise ImportError(
                "Install the optional dependency: uv pip install sentence-transformers"
            ) from exc
        self.model_name = model_name
        self.prefix = prefix
        self._model = SentenceTransformer(model_name)

    def encode(self, texts: list[str]) -> np.ndarray:
        return np.asarray(
            self._model.encode([self.prefix + t for t in texts], show_progress_bar=False)
        )


class HashingEncoder:
    """Deterministic, offline stand-in for tests and CI. NOT semantically meaningful.

    Identical text always maps to an identical vector; different text maps to a
    pseudo-random one. That is enough to test the plumbing around an encoder.
    """

    def __init__(self, dim: int = 64) -> None:
        self.dim = dim

    def _one(self, text: str) -> np.ndarray:
        seed = int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest()[:8], "big")
        return np.random.default_rng(seed).standard_normal(self.dim)

    def encode(self, texts: list[str]) -> np.ndarray:
        return np.stack([self._one(t) for t in texts])
