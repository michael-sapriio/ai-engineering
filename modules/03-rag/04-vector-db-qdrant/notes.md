# Vector database basics: concept note

## Concept
- A **point** is an id, a vector and an optional payload (JSON metadata). A **collection** is the named
  container for points of the same dimension and distance metric; both are fixed when it is created.
- **Upsert** inserts new points and updates existing ones with the same id, so a load can be re-run safely.
- A **payload filter** restricts which points can match before results are returned:
  `must` = AND, `should` = OR, `must_not` = NOT. Filtering changes which points are eligible, not how
  a point is scored.
- **Cosine** distance ignores vector length. A collection's dimension must equal the embedding model's
  dimension, so switching models means a new collection.

## Decision record
| Option | Pros | Cons | Chosen? |
|---|---|---|---|
| Qdrant in-memory local mode | No server, works in CI and on Windows, fast to iterate | Prototype scale; not a production or performance proxy | Tests and walkthroughs |
| Qdrant server (Docker) | Real index behaviour, payload indexes, persistence | Needs Docker | Planned for the benchmark |
| Filter builder over raw `models.Filter` | Short, readable, tested semantics | Covers equality and any-of only; ranges and geo need raw models | Yes, extend when needed |
| Per-sub-module encoder copy | Each sub-module runs on its own | Small duplication with `03-embeddings` | Yes; promote to `libs/` if a third copy is needed |

## What I would do differently
_Fill in after the benchmark is run._
