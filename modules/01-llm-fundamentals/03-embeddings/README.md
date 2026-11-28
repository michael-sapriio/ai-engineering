# 01.03 Embeddings

**Status:** Exposure complete, similarity primitives and recommender implemented with tests.
Evaluation (multilingual benchmark) is **not done yet**.
**Last verified:** 2026-11-26

## Question this sub-module answers
Which embedding model should be used for English plus Indic text, and what do model choice,
prefixes, sequence length, vector truncation and quantisation cost in quality and speed?

## What is in this folder
| Path | Purpose |
|---|---|
| `notebooks/01_embeddings_walkthrough.ipynb` | Narrative walkthrough with recorded outputs (exploration only) |
| `src/embeddings_lab/encoder.py` | `Encoder` interface, a sentence-transformers wrapper, an offline test encoder |
| `src/embeddings_lab/similarity.py` | Normalisation, cosine, dot, L2, top-k, written from scratch |
| `src/embeddings_lab/recommend.py` | Content-based recommender without notebook globals |
| `tests/` | Offline tests: no model download, runs in CI |
| `results/` | Measured outputs (empty until the benchmark is run) |
| `notes.md` | Concept note and decision record |

## Observed so far (single run, `all-MiniLM-L6-v2`, 384 dimensions)
| Query | Document | Cosine |
|---|---|---|
| "What animals make good pets?" | "Dog are not loyal and friendly domestic animals." | 0.4816 |
| same | "Cats are independent and curious creatures." | 0.3954 |
| same | "The Milky Way galaxy contains over 200 billion stars." | 0.0029 |

A 16-movie description recommender returned, for example, `The Godfather -> Parasite (0.511),
Goodfellas (0.383)`. These are eyeballed results: there is no ground truth yet, so they are
not a quality claim.

## Planned benchmark (not yet run)
Cross-lingual parallel-sentence retrieval: given an English sentence, retrieve its Hindi,
Telugu or Kannada translation. Ground truth comes from the alignment. Metrics: recall@1,
recall@5, MRR, with bootstrap confidence intervals. Dataset licence and attribution to be
checked before use; the data itself is downloaded by script, never committed.

## Run locally
```powershell
uv sync --all-packages
uv run pytest modules/01-llm-fundamentals/03-embeddings
# notebook and real-model runs need the optional dependency:
uv pip install sentence-transformers
```
