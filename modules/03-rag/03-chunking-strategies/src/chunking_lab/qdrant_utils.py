"""Small helpers around Qdrant: connect (server first, local mode as fallback), index, search."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
from qdrant_client import QdrantClient, models

from .chunk import Chunk
from .encoders import Encoder


def _remote_client(url: str, timeout: int) -> QdrantClient:
    """Connect without the client's background version-compatibility check.

    That check runs in a thread and warns when no server answers, which is the normal first step
    of `get_client`. The trade-off: a client/server version mismatch will not be flagged. Client
    versions without the option are handled by retrying without it.
    """
    try:
        return QdrantClient(url=url, timeout=timeout, check_compatibility=False)
    except TypeError:
        return QdrantClient(url=url, timeout=timeout)


def get_client(
    url: str = "http://localhost:6333",
    fallback: str = ".qdrant_local",
    timeout: int = 3,
) -> tuple[QdrantClient, str]:
    """Use a Qdrant server if one answers at `url`; otherwise use local mode.

    `fallback` is a folder for persistent local mode, or ":memory:" for throwaway local mode.
    Returns the client and a short description of which mode was used.
    """
    try:
        client = _remote_client(url, timeout)
        client.get_collections()
        return client, f"server ({url})"
    except Exception:
        pass
    if fallback == ":memory:":
        return QdrantClient(":memory:"), "local mode (memory)"
    return QdrantClient(path=fallback), f"local mode (disk: {fallback})"


@dataclass(frozen=True)
class Retrieved:
    score: float
    id: int
    text: str
    context: str | None = None
    section: str | None = None

    @property
    def shown(self) -> str:
        return self.context or self.text


def index_chunks(
    client: QdrantClient, collection: str, chunks: Sequence[Chunk], encoder: Encoder
) -> int:
    """(Re)create `collection` and store one point per chunk. Returns the number of points."""
    if not chunks:
        raise ValueError("no chunks to index")
    vectors = np.asarray(encoder.encode([c.to_embed for c in chunks]), dtype=float)
    if client.collection_exists(collection):
        client.delete_collection(collection)
    client.create_collection(
        collection_name=collection,
        vectors_config=models.VectorParams(size=vectors.shape[1], distance=models.Distance.COSINE),
    )
    points = [
        models.PointStruct(
            id=c.id,
            vector=v.tolist(),
            payload={"text": c.text, "context": c.context, "section": c.section},
        )
        for c, v in zip(chunks, vectors, strict=True)
    ]
    client.upsert(collection_name=collection, points=points, wait=True)
    return len(points)


def search_chunks(
    client: QdrantClient, collection: str, encoder: Encoder, query: str, k: int = 3
) -> list[Retrieved]:
    vector = np.asarray(encoder.encode([query])[0], dtype=float).tolist()
    result = client.query_points(
        collection_name=collection, query=vector, limit=k, with_payload=True
    )
    return [
        Retrieved(
            score=float(p.score),
            id=int(p.id),
            text=(p.payload or {}).get("text", ""),
            context=(p.payload or {}).get("context"),
            section=(p.payload or {}).get("section"),
        )
        for p in result.points
    ]
