"""Run several chunking strategies through the same questions and compare them."""

from __future__ import annotations

from qdrant_client import QdrantClient

from .chunk import Chunk, word_count
from .encoders import Encoder
from .evaluate import Question, StrategyResult, evaluate_retrieval
from .qdrant_utils import index_chunks, search_chunks


def run_experiment(
    strategies: dict[str, list[Chunk]],
    questions: list[Question],
    encoder: Encoder,
    client: QdrantClient,
    k: int = 3,
    collection_prefix: str = "chunk_",
) -> list[StrategyResult]:
    """One Qdrant collection per strategy; every strategy sees the same questions and encoder."""
    results = []
    for name, chunks in strategies.items():
        collection = f"{collection_prefix}{name}"
        index_chunks(client, collection, chunks, encoder)
        metrics = evaluate_retrieval(
            lambda q, kk, c=collection: search_chunks(client, c, encoder, q, kk), questions, k
        )
        results.append(
            StrategyResult(
                name=name,
                n_chunks=len(chunks),
                mean_chunk_words=sum(word_count(c.text) for c in chunks) / len(chunks),
                n_questions=len(questions),
                **metrics,
            )
        )
    return results


def format_table(results: list[StrategyResult], k: int = 3) -> str:
    """Plain-text table. Counts are shown as hits/questions on purpose: with a small question
    set, percentages would suggest more precision than the data has."""
    cols = ["strategy", "chunks", "avg words", "hit@1", f"hit@{k}", "MRR", "ctx words"]
    widths = (24, 7, 10, 8, 8, 7, 11)
    header = f"{cols[0]:<{widths[0]}}" + "".join(
        f"{c:>{w}}" for c, w in zip(cols[1:], widths[1:], strict=True)
    )
    lines = [header, "-" * len(header)]
    for r in results:
        lines.append(
            f"{r.name:<24}{r.n_chunks:>7}{r.mean_chunk_words:>10.0f}"
            f"{f'{r.hit_at_1}/{r.n_questions}':>8}{f'{r.hit_at_k}/{r.n_questions}':>8}"
            f"{r.mrr:>7.2f}{r.mean_context_words:>11.0f}"
        )
    return "\n".join(lines)
