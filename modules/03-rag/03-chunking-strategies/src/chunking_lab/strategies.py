"""Chunking strategies, each a plain function from text to a list of `Chunk`.

Every strategy keeps the same contract: nothing is dropped (all body words end up in some chunk)
and chunk ids are sequential. Which strategy retrieves best is decided by measurement
(`experiment.py`), not by this file.
"""

from __future__ import annotations

import re

import numpy as np

from .chunk import Chunk, word_count
from .encoders import Encoder
from .markdown import parse_sections

# ---------------------------------------------------------------- helpers

_SENT_END = re.compile(r"(?<=[.!?])\s+")


def split_sentences(text: str) -> list[str]:
    """Naive sentence splitter: paragraphs first, then after . ! ? followed by whitespace.

    Known limits: abbreviations ("e.g. the") and numbered list items ("1. ") are split wrongly.
    Decimals such as "3.5 days" are kept together because no whitespace follows the dot.
    """
    out: list[str] = []
    for paragraph in re.split(r"\n\s*\n", text):
        paragraph = paragraph.strip()
        if paragraph:
            out.extend(s.strip() for s in _SENT_END.split(paragraph) if s.strip())
    return out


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


# ---------------------------------------------------------------- 1. fixed size


def chunk_fixed_words(text: str, size: int = 70, overlap: int = 0) -> list[Chunk]:
    """Fixed windows of `size` words, optionally overlapping. Ignores all structure."""
    words = text.split()
    return [
        Chunk(id=i, text=" ".join(win)) for i, (_, win) in enumerate(_windows(words, size, overlap))
    ]


# ---------------------------------------------------------------- 2. recursive

_LEVELS: tuple[tuple[str, str], ...] = (
    (r"\n\s*\n", "\n\n"),  # paragraphs
    (r"\n", "\n"),  # lines
    (r"(?<=[.!?])\s+", " "),  # sentences
    (r"\s+", " "),  # words
)


def _recursive(text: str, size: int, levels: tuple[tuple[str, str], ...]) -> list[str]:
    if word_count(text) <= size or not levels:
        return [text]
    pattern, join = levels[0]
    pieces: list[str] = []
    for part in re.split(pattern, text):
        if part.strip():
            pieces.extend(_recursive(part.strip(), size, levels[1:]))
    merged: list[str] = []
    current = ""
    for piece in pieces:
        candidate = piece if not current else current + join + piece
        if word_count(candidate) <= size:
            current = candidate
        else:
            if current:
                merged.append(current)
            current = piece
    if current:
        merged.append(current)
    return merged


def chunk_recursive(text: str, size: int = 70) -> list[Chunk]:
    """Split on the biggest natural boundary that fits: paragraph, line, sentence, then word.

    Small neighbouring pieces are merged back together up to `size` words.
    """
    return [Chunk(id=i, text=t) for i, t in enumerate(_recursive(text, size, _LEVELS))]


# ---------------------------------------------------------------- 3. structure aware


def chunk_sections(
    text: str, size: int = 60, overlap: int = 0, header: bool = False
) -> list[Chunk]:
    """Fixed windows inside each markdown section, so no chunk crosses a heading.

    With `header=True` the section path is added to the text that is *embedded* (not to the stored
    text), so a chunk about "160 USD" is embedded together with its section path.
    """
    chunks: list[Chunk] = []
    for sec in parse_sections(text):
        for _, win in _windows(sec.body.split(), size, overlap):
            body = " ".join(win)
            chunks.append(
                Chunk(
                    id=len(chunks),
                    text=body,
                    section=sec.path,
                    embed_text=f"{sec.path}\n{body}" if header else None,
                )
            )
    return chunks


# ---------------------------------------------------------------- 4. sentence window


def chunk_sentence_window(text: str, window: int = 1) -> list[Chunk]:
    """Embed single sentences, but show the model each one plus `window` neighbours per side."""
    if window < 0:
        raise ValueError("window must be >= 0")
    chunks: list[Chunk] = []
    for sec in parse_sections(text):
        sentences = split_sentences(sec.body)
        for i, sentence in enumerate(sentences):
            lo, hi = max(0, i - window), min(len(sentences), i + window + 1)
            chunks.append(
                Chunk(
                    id=len(chunks),
                    text=sentence,
                    section=sec.path,
                    context=" ".join(sentences[lo:hi]),
                )
            )
    return chunks


# ---------------------------------------------------------------- 5. parent-child


def chunk_parent_child(text: str, child_size: int = 40, overlap: int = 0) -> list[Chunk]:
    """Embed small child windows, but return the whole parent section as context."""
    chunks: list[Chunk] = []
    for sec in parse_sections(text):
        for _, win in _windows(sec.body.split(), child_size, overlap):
            chunks.append(
                Chunk(id=len(chunks), text=" ".join(win), section=sec.path, context=sec.body)
            )
    return chunks


# ---------------------------------------------------------------- 6. semantic


def chunk_semantic(
    text: str, encoder: Encoder, percentile: float = 25.0, max_words: int = 120
) -> list[Chunk]:
    """Start a new chunk where neighbouring sentences are least similar.

    Similarity between each pair of consecutive sentences is computed with `encoder`; a break goes
    after every pair at or below the given percentile of those similarities, and also whenever
    the next sentence would push the chunk past `max_words`.
    """
    pairs = [(s, sec.path) for sec in parse_sections(text) for s in split_sentences(sec.body)]
    if not pairs:
        return []
    sentences = [s for s, _ in pairs]
    vectors = np.asarray(encoder.encode(sentences), dtype=float)
    norms = np.maximum(np.linalg.norm(vectors, axis=1, keepdims=True), 1e-12)
    unit = vectors / norms
    sims = np.sum(unit[:-1] * unit[1:], axis=1) if len(sentences) > 1 else np.array([])
    threshold = float(np.percentile(sims, percentile)) if len(sims) else 0.0

    chunks: list[Chunk] = []
    current: list[str] = []
    start_section = pairs[0][1]
    for i, sentence in enumerate(sentences):
        if current and word_count(" ".join(current + [sentence])) > max_words:
            chunks.append(Chunk(id=len(chunks), text=" ".join(current), section=start_section))
            current, start_section = [], pairs[i][1]
        if not current:
            start_section = pairs[i][1]
        current.append(sentence)
        if i < len(sims) and sims[i] <= threshold:
            chunks.append(Chunk(id=len(chunks), text=" ".join(current), section=start_section))
            current = []
    if current:
        chunks.append(Chunk(id=len(chunks), text=" ".join(current), section=start_section))
    return chunks
