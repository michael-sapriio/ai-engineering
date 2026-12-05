"""Anything with `encode(list[str]) -> array` can embed text, including a SentenceTransformer.

`BagOfWordsEncoder` is an offline, deterministic stand-in so the code can be tested without
downloading a model. It counts shared words, NOT meaning, so never use it to judge chunking quality.
(The same class exists in 01-rag-anatomy; promote to `libs/` if it is needed in a third place.)
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from typing import Protocol

import numpy as np


class Encoder(Protocol):
    def encode(self, texts: list[str]) -> np.ndarray: ...


_STOPWORDS = frozenset(
    "a an and are as at be by can do does for from how i if in is it my of on or "
    "the to was what when which who will with you your".split()
)


def _tokens(text: str) -> list[str]:
    out = []
    for tok in re.findall(r"[a-z0-9]+", text.lower()):
        if tok in _STOPWORDS:
            continue
        out.append(tok[:-1] if len(tok) > 3 and tok.endswith("s") else tok)  # crude plural strip
    return out


class BagOfWordsEncoder:
    """Word-count vectors over a fixed vocabulary. Call `fit` on your texts first."""

    def __init__(self) -> None:
        self._vocab: dict[str, int] = {}

    def fit(self, texts: Iterable[str]) -> BagOfWordsEncoder:
        words = sorted({tok for text in texts for tok in _tokens(text)})
        self._vocab = {word: i for i, word in enumerate(words)}
        return self

    @property
    def dim(self) -> int:
        return len(self._vocab)

    def encode(self, texts: list[str]) -> np.ndarray:
        if not self._vocab:
            raise RuntimeError("call fit(texts) before encode()")
        out = np.zeros((len(texts), self.dim))
        for row, text in enumerate(texts):
            for tok in _tokens(text):
                col = self._vocab.get(tok)
                if col is not None:
                    out[row, col] += 1.0
        return out
