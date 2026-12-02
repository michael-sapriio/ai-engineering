# 03.01 RAG anatomy: ingest, retrieve, generate

**Status:** Exposure complete. The four pipeline stages are implemented with offline tests.
Retrieval and answer *quality* are **not evaluated yet**.
**Last verified:** 2026-11-30

## Question this sub-module answers
What are the stages of a RAG system, what can go wrong at each one, and when is RAG the wrong tool?

## What is in this folder
| Path | Purpose |
|---|---|
| `notebooks/01_rag_walkthrough.ipynb` | End-to-end walkthrough: ingestion, retrieval, generation with Groq |
| `src/rag_anatomy/chunking.py` | `chunk_fixed_words` (baseline) and `chunk_by_section` (section-aware, with overlap) |
| `src/rag_anatomy/index.py` | A small numpy cosine index with the same `add`/`search` shape as a vector database |
| `src/rag_anatomy/pipeline.py` | `Retriever`, numbered-source prompt, `answer_question` with an optional score gate |
| `src/rag_anatomy/encoders.py` | Embedder interface and an offline word-overlap encoder for tests |
| `data/northwind_policies.md` | A fictional company handbook written for this repo (safe to publish) |
| `data/questions.json` | Eight sample questions with the section and fact each should surface |
| `tests/` | 32 offline tests, no model download and no API key |
| `notes.md` | Concept note, decision record and the limits of RAG |

## What the tests pin down
- Chunks respect the size limit, cover every word in order, overlap as requested, and (for
  `chunk_by_section`) never cross a heading and always carry their section name.
- Invalid chunk size or overlap is rejected; an empty document gives no chunks.
- The index returns hits sorted by score and respects `k`; an empty index returns nothing.
- The prompt sends numbered sources with their section to the model, and the question last.
- With a `min_score` gate, a weak match returns the refusal message **without calling the model**.
- `answer_question` always returns a `RagResult`, including for an empty index.
- A plumbing check: with a word-overlap encoder, the expected section is in the top 3 hits for all
  8 sample questions. This checks that the stages are wired correctly. It says nothing about the
  quality of a real embedding model.

## Observed so far
No results recorded yet. The notebook's outputs are empty by design (see the status note in the
notebook). Run it top to bottom and record what you see in `results/`.

## Planned (not yet done)
- A golden retrieval set with real questions (05.02), then recall@k for the baseline vs section-aware
  chunking with a real embedding model (03.03).
- Calibrate `min_score` on that set so refusals are neither too eager nor too rare (03.08).
- A decision record for RAG vs long-context vs fine-tuning, including whole-document questions (03.01).

## Run locally
```powershell
uv sync --all-packages
uv run pytest modules/03-rag/01-rag-anatomy
# notebook: see INSTALL.md (needs sentence-transformers, groq and a GROQ_API_KEY)
```
