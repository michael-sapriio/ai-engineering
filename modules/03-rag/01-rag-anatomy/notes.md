# RAG anatomy: concept note

## Concept
RAG answers from your documents instead of from what a model memorised. It has four stages:

1. **Ingestion:** load, chunk, embed and index the documents (done once, repeated when documents change).
2. **Retrieval:** embed the question and fetch the nearest chunks.
3. **Augmentation:** place the chunks in the prompt, numbered so the answer can cite them.
4. **Generation:** the model answers using only those chunks.

Each stage fails in its own way: bad chunks hide the answer, weak retrieval misses it, and a model that is not
held to the sources invents one. Evaluating the stages separately (03.08) is how you find which one failed.

## Decision record
| Decision | Options | Chosen | Tradeoff accepted |
|---|---|---|---|
| Chunking default | Fixed words, or by section with overlap | By section, size 60, overlap 10 in the tests | Needs structured input (headings); plain text falls back to fixed windows |
| Vector index in `src` | numpy in-memory, or Qdrant | numpy | Not a scale or latency proxy; the Qdrant store from 03.04 plugs into the same `add`/`search` shape |
| LLM access | Groq SDK directly, or the shared `llm_client` interface | `llm_client.LLMClient` | One more abstraction, but the pipeline runs on local Ollama, a hosted API or a fake in tests |
| Refusing weak matches | Always answer, or gate on retrieval score | Optional `min_score`, off by default | The right threshold depends on the embedding model and must be calibrated, so no default is claimed |
| Test encoder | Hashing words into buckets, or a fitted vocabulary | Fitted vocabulary | Needs `fit` first; hashing was stateless but unrelated words collided and gave misleading scores |

## When not to use RAG
The first version of the notebook ended by asking "What are the main topics covered in this document?". Top-k
retrieval returned five chunks from five unrelated sections, so any answer could only describe those five.
Whole-document questions (summaries, "what are all the...") need a different approach: summarise section by
section, or fit the document in a long context. The planned decision record (03.01) should measure this
instead of asserting it.

## What the first version got wrong
- Chunks cut through sentences, and headings were merged into the text, so the prompt asked the model to cite
  section names that no chunk carried.
- `retrieve` always returned `top_k` chunks, so the "no chunks found" branch was dead code and there was no
  way to refuse a weak match.
- `rag` returned a string in one branch and a tuple in the other.
- There was no overlap, so an answer split across a boundary could be missed.

## What I would do differently
_Fill in after the evaluation is run._
