# 03.04 Vector database basics and filtering (Qdrant)

**Status:** Exposure complete. Collection wrapper, filter builder and offline tests implemented.
Index and filter *evaluation* is **not done yet**.
**Last verified:** 2026-11-29

## Question this sub-module answers
How do you store embeddings with metadata, search them, and restrict results with payload filters
(`must`, `should`, `must_not`), and what do indexes and filters cost in recall, latency and memory?

## What is in this folder
| Path | Purpose |
|---|---|
| `notebooks/01_qdrant_basics.ipynb` | Collections, points, upsert and query walkthrough |
| `notebooks/02_qdrant_filtering.ipynb` | Payload filtering walkthrough |
| `src/vectordb_lab/store.py` | `VectorStore`: idempotent collection setup, upsert, search with threshold and filter |
| `src/vectordb_lab/filters.py` | `build_filter`: dictionaries to Qdrant filters (`must`, `should`, `must_not`) |
| `src/vectordb_lab/encoders.py` | Encoder interface, a sentence-transformers wrapper, an offline test encoder |
| `tests/` | 20 offline tests against a real in-memory Qdrant client; no model download |
| `results/` | Measured outputs (empty until the benchmark is run) |
| `notes.md` | Concept note and decision record |

## What the tests pin down
- Creating a collection twice is safe and keeps data; a different embedding dimension is rejected.
- Upserting the same ids updates instead of duplicating.
- `score_threshold` never returns a hit below the threshold.
- `must` is AND, `should` is OR, `must_not` is NOT, and a list value means any-of.
- A filter changes *which* documents return, never the score of a document.
- A `role = public` filter never returns an admin document across 100 random queries (a seed for
  the access-control tests in 03.09).

## Observed so far (single run, `all-MiniLM-L6-v2`, recorded on Colab)
| Query | Filter | Result (cosine) |
|---|---|---|
| "What animals make good pets?" (3 docs, threshold 0.30) | none | Dogs 0.5665, Cats 0.3954 |
| "computers and learning" | category = technology | Machine learning 0.5866, Quantum computing 0.2587 |
| "astronomy and stars" | category = science AND role = public | Milky Way 0.3869 only |

These are eyeballed examples on six tiny documents, not a quality or performance claim.

## Planned benchmark (not yet run)
Compare Qdrant index settings against an exact brute-force baseline on a real corpus: recall@10 vs exact
search, p50 and p95 latency, memory and build time, plus the effect of payload indexes on filtered queries
at different filter selectivity (1%, 10%, 50% of documents). Add one non-Qdrant baseline (for example FAISS
or pgvector). This needs a Qdrant **server** (for example via Docker); in-memory local mode is for
prototyping and may not reflect server index behaviour (verify in the Qdrant documentation).

## Run locally
```powershell
uv sync --all-packages
uv run pytest modules/03-rag/04-vector-db-qdrant
# notebooks and real-model runs need the optional dependency:
uv pip install sentence-transformers
```
