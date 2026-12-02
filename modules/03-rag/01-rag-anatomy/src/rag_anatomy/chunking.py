"""Stage 1: turn a document into chunks.

Two strategies, deliberately simple:
  * chunk_fixed_words: fixed-size word windows, optional overlap (the notebook's baseline).
  * chunk_by_section: the same windows, but never crossing a markdown heading, and each
    chunk remembers its section so answers can cite it.

Comparing strategies by retrieval quality is the job of sub-module 03.03.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

_HEADING = re.compile(r"^#{1,6}\s+(.*\S)\s*$")


@dataclass(frozen=True)
class Chunk:
    index: int
    text: str
    section: str | None = None
    start_word: int = 0  # word offset inside its section (or the whole text for fixed chunks)


def _windows(words: list[str], size: int, overlap: int) -> list[tuple[int, list[str]]]:
    if size < 1:
        raise ValueError("size must be >= 1")
    if not 0 <= overlap < size:
        raise ValueError("overlap must satisfy 0 <= overlap < size")
    out: list[tuple[int, list[str]]] = []
    start = 0
    while words:
        out.append((start, words[start : start + size]))
        if start + size >= len(words):
            break
        start += size - overlap
    return out


def chunk_fixed_words(text: str, size: int = 50, overlap: int = 0) -> list[Chunk]:
    """Slide a window of `size` words over the text. Headings are treated as plain text."""
    words = text.split()
    return [
        Chunk(index=i, text=" ".join(win), start_word=start)
        for i, (start, win) in enumerate(_windows(words, size, overlap))
    ]


def _sections(text: str) -> list[tuple[str | None, list[str]]]:
    sections: list[tuple[str | None, list[str]]] = [(None, [])]
    for line in text.splitlines():
        match = _HEADING.match(line.strip())
        if match:
            sections.append((match.group(1), []))
        else:
            sections[-1][1].extend(line.split())
    return [(name, words) for name, words in sections if words]


def chunk_by_section(text: str, size: int = 50, overlap: int = 0) -> list[Chunk]:
    """Chunk each markdown section separately, so no chunk spans two sections."""
    chunks: list[Chunk] = []
    for name, words in _sections(text):
        for start, win in _windows(words, size, overlap):
            chunks.append(
                Chunk(index=len(chunks), text=" ".join(win), section=name, start_word=start)
            )
    return chunks
