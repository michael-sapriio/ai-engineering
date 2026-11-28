"""Similarity primitives, implemented from scratch and checked against references."""

from __future__ import annotations

import numpy as np


def normalize(x: np.ndarray, eps: float = 1e-12) -> np.ndarray:
    """Scale each row to unit L2 norm. A zero vector stays zero instead of becoming NaN."""
    x = np.atleast_2d(np.asarray(x, dtype=float))
    norms = np.linalg.norm(x, axis=1, keepdims=True)
    return x / np.maximum(norms, eps)


def dot_matrix(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return np.atleast_2d(a) @ np.atleast_2d(b).T


def cosine_matrix(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Cosine similarity of every row of `a` against every row of `b`.

    Cosine is the dot product of L2-normalised vectors, so it ignores vector length.
    """
    return dot_matrix(normalize(a), normalize(b))


def l2_distance_matrix(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    a, b = np.atleast_2d(a), np.atleast_2d(b)
    diff = a[:, None, :] - b[None, :, :]
    return np.linalg.norm(diff, axis=2)


def top_k(
    query: np.ndarray,
    matrix: np.ndarray,
    k: int = 3,
    exclude: int | None = None,
) -> list[tuple[int, float]]:
    """Indices and cosine scores of the `k` rows of `matrix` closest to `query`.

    `exclude` removes one row (typically the query item itself) before ranking.
    """
    if k < 1:
        raise ValueError("k must be >= 1")
    scores = cosine_matrix(query, matrix)[0]
    order = np.argsort(-scores, kind="stable")
    ranked = [(int(i), float(scores[i])) for i in order if i != exclude]
    return ranked[:k]
