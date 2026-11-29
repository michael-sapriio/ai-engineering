"""A small, testable wrapper around a Qdrant collection.

Defaults to an in-memory client: no server, nothing written to disk. Pass `path=` for
local persistence or your own `client` (for example one pointing at a Qdrant server).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any

import numpy as np
from qdrant_client import QdrantClient, models


@dataclass(frozen=True)
class Document:
    id: int
    text: str
    payload: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Hit:
    id: int | str
    score: float
    text: str
    payload: dict[str, Any]


class VectorStore:
    def __init__(
        self,
        collection: str,
        dim: int,
        distance: models.Distance = models.Distance.COSINE,
        client: QdrantClient | None = None,
        path: str | None = None,
    ) -> None:
        self.collection = collection
        self.dim = dim
        self.client = client or (QdrantClient(path=path) if path else QdrantClient(":memory:"))
        self._ensure_collection(distance)

    def _ensure_collection(self, distance: models.Distance) -> None:
        if not self.client.collection_exists(self.collection):
            self.client.create_collection(
                collection_name=self.collection,
                vectors_config=models.VectorParams(size=self.dim, distance=distance),
            )
            return
        existing = self.client.get_collection(self.collection).config.params.vectors
        if isinstance(existing, models.VectorParams) and existing.size != self.dim:
            raise ValueError(
                f"collection {self.collection!r} has dimension {existing.size}, "
                f"but this store was created with dim={self.dim} "
                "(did you switch embedding models?)"
            )

    def upsert(self, documents: Sequence[Document], vectors: np.ndarray) -> None:
        """Insert or update points. Re-running with the same ids updates, never duplicates."""
        if len(documents) != len(vectors):
            raise ValueError(f"{len(documents)} documents but {len(vectors)} vectors")
        points = [
            models.PointStruct(
                id=doc.id,
                vector=np.asarray(vec, dtype=float).tolist(),
                payload={**doc.payload, "text": doc.text},
            )
            for doc, vec in zip(documents, vectors, strict=True)
        ]
        self.client.upsert(collection_name=self.collection, points=points, wait=True)

    def count(self) -> int:
        return self.client.count(collection_name=self.collection, exact=True).count

    def search(
        self,
        vector: np.ndarray,
        k: int = 3,
        score_threshold: float | None = None,
        query_filter: models.Filter | None = None,
    ) -> list[Hit]:
        result = self.client.query_points(
            collection_name=self.collection,
            query=np.asarray(vector, dtype=float).tolist(),
            query_filter=query_filter,
            limit=k,
            score_threshold=score_threshold,
            with_payload=True,
        )
        return [
            Hit(
                id=p.id,
                score=float(p.score),
                text=(p.payload or {}).get("text", ""),
                payload=dict(p.payload or {}),
            )
            for p in result.points
        ]

    def close(self) -> None:
        self.client.close()
