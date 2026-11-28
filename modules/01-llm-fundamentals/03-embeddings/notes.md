# Embeddings: concept note

## Concept
An embedding model maps text to a fixed-length vector so that texts with similar meaning land
near each other. Retrieval then reduces to nearest-neighbour search over those vectors.

- **Cosine similarity** is the dot product of L2-normalised vectors, so it ignores vector length.
- For unit-length vectors, ranking by cosine and by L2 distance gives the same order
  (`||a-b||^2 = 2 - 2cos(a,b)`). This is covered by a test, not just asserted here.
- Embeddings capture topical similarity far more reliably than logical relations such as
  negation. The walkthrough contains one accidental data point (see the notebook); the planned
  benchmark isolates it.

## Decision record
| Option | Pros | Cons | Chosen? |
|---|---|---|---|
| `all-MiniLM-L6-v2` | Small, fast on CPU, familiar baseline | Trained mainly on English; verify against its model card before using on Indic text | Walkthrough only |
| Multilingual model(s) | Designed for cross-lingual retrieval | Larger, slower on CPU; may need query/passage prefixes | To be decided by the benchmark |

## What I would do differently
_Fill in after the benchmark is run._
