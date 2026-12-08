# Module 03 · Sub-module 02 — RAG with Docling Hierarchical Chunking

A compact, runnable RAG pipeline over a structured PDF. Each chunk keeps its heading path
(`AtliqAI HR Policies > Leave Policy > Casual Leave`), which improves retrieval, enables section-scoped search, and lets the LLM cite its source.

```mermaid
flowchart LR
    A[PDF] --> B[Docling parse]
    B --> C[Hierarchy fix<br/>PDF bookmarks]
    C --> D[Hierarchical chunks<br/>+ heading path]
    D --> E[Embeddings<br/>MiniLM 384d]
    E --> F[(Qdrant<br/>cosine)]
    Q[Question] --> G[Embed query]
    G --> F
    F --> H[Top-k chunks]
    H --> I[Groq LLM<br/>grounded prompt]
    I --> J[Answer + section citations]
```

## Quick start

```bash
cd module-03-rag/02-rag-with-docling-chunks

python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env                                  # add your Groq API key
jupyter lab rag_with_docling_chunks.ipynb
```

Requires Python 3.10+. A free Groq key is available at <https://console.groq.com/keys>. If `GROQ_API_KEY` is not set, the notebook prompts for it.
The first run downloads Docling's layout/OCR models and the embedding model, so it can take a few minutes.

## Folder structure

```
02-rag-with-docling-chunks/
├── rag_with_docling_chunks.ipynb   # the notebook (outputs stripped)
├── requirements.txt                # dependency ranges
├── .env.example                    # template for secrets (copy to .env)
├── .gitignore                      # keeps .env, qdrant_data/ and downloaded PDFs out of git
├── data/                           # downloaded PDF lands here (git-ignored)
└── README.md
```

Created at run time (git-ignored): `data/AtliqAI_HR_Policies.pdf`, `qdrant_data/`.

## Configuration

All settings are in the notebook's **Configuration** cell.

| Setting | Default | Notes |
|---|---|---|
| `SOURCE_URL` | sample HR-policy PDF | Swap in your own PDF URL; update `PDF_PATH` to match |
| `EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | 384-d, CPU-friendly |
| `GROQ_MODEL` | `openai/gpt-oss-20b` | Overridable with the `GROQ_MODEL` env var |
| `TOP_K` | `5` | Chunks passed to the LLM |
| `TEMPERATURE` | `0.2` | Low for factual answers |

## Reference values from the original Colab run

Use these as a rough regression check. They come from the original run, which used a URL source and therefore **did not use the PDF bookmarks** (see below),
so your chunk count may differ slightly.

| Check | Original value |
|---|---|
| Chunks | 45 |
| Embedding matrix | (45, 384) |
| Top hit for "What is the leave policy?" | `Leave Policy > Leave Without Pay` (score ≈ 0.52) |
| "How many casual leaves am I entitled to?" | 12 per calendar year |

## What changed from the source notebook

| Change | Reason |
|---|---|
| PDF is downloaded locally and the path is passed to `ResultPostprocessor(result, source=...)` | The original passed a URL to Docling, so the postprocessor received only the bare filename, could not open it, and skipped bookmark-based heading repair (the `Path or String-sources must point to a local path…` message in the old output). The sample PDF has 54 bookmarks (checked with PyMuPDF) that were therefore unused. |
| `recreate_collection` → `collection_exists` + `delete_collection` + `create_collection` | `recreate_collection` is deprecated in current `qdrant-client` |
| Vector size taken from `embeddings.shape[1]` | `get_sentence_embedding_dimension` was renamed in newer `sentence-transformers` |
| Qdrant path `/tmp/my_qdrant` → `./qdrant_data` (git-ignored) | `/tmp` is wiped between sessions |
| Added optional `section=` filter to `retrieve()` and `rag()` | The old docstring described a `section_filter` argument that did not exist |
| `rag()` always returns `(answer, chunks)` | It previously returned a bare string on the "no results" path and a tuple otherwise |
| Context blocks label each source with its heading path | Makes the "cite the section" instruction in the prompt achievable |
| Default model `openai/gpt-oss-safeguard-20b` → `openai/gpt-oss-20b` | Groq lists the safeguard model as a *preview*, safety-tuned model; `gpt-oss-20b` is a production-tier model at the same listed price |
| Removed unused imports, the Colab `!pip install`, and embedded slide images | Smaller diffs and a repo-friendly notebook (≈785 KB → ≈22 KB) |
| Added a grounding test (out-of-document question) and a limitations section | Verifies the "don't make things up" behaviour |

## Known limitations

- No minimum-score cut-off: `retrieve()` always returns *k* chunks, even weak ones.
- Dense retrieval only; exact-term queries may benefit from hybrid (dense + BM25) search.
- No quantitative retrieval evaluation yet (build a question → gold-section set and track hit-rate@k).
- Qdrant local mode allows one process per `qdrant_data/` folder.

## References

- Docling: <https://github.com/docling-project/docling>
- docling-hierarchical-pdf: <https://pypi.org/project/docling-hierarchical-pdf/>
- Qdrant client docs: <https://python-client.qdrant.tech/>
- Groq supported models: <https://console.groq.com/docs/models>
- Sample PDF: <https://github.com/tnahddisttud/sample-doc>
