# 03.03 Chunking strategies

**Status:** Exposure complete. Six chunking strategies are implemented with offline tests, and a walkthrough
notebook compares them on Qdrant. **Not yet run with a real embedding model, so no results are recorded.**
**Last verified:** 2026-12-05

## Question this sub-module answers
How should a document be cut into chunks, and what does each choice cost in retrieval quality and in the amount of
text handed to the model?

## What is in this folder
| Path | Purpose |
|---|---|
| `notebooks/01_chunking_strategies_walkthrough.ipynb` | Runs each strategy on one document, indexes each into Qdrant, compares them |
| `src/chunking_lab/strategies.py` | Fixed, recursive, structure-aware, sentence-window, parent-child and semantic chunking |
| `src/chunking_lab/markdown.py` | Section parser with heading paths that ignores `#` inside code fences |
| `src/chunking_lab/qdrant_utils.py` | Connect (server, else local mode), index, search |
| `src/chunking_lab/evaluate.py`, `experiment.py` | Answer-containment hit@k, MRR, context size, comparison table |
| `data/northwind_ops_handbook.md` | A fictional handbook with FAQ, prose, a table, a command listing, a nested spec and notes |
| `data/questions.json` | 19 questions, each with the exact fact that answers it and a question type |
| `docs/qdrant-local-setup.md` | Setting Qdrant up on Windows, with a no-install fallback |
| `tests/` | 48 offline tests, no model download and no running server |
| `notes.md` | Concept note, decision record, limits of this experiment |

## What the tests pin down
- Every strategy keeps all body text, produces sequential ids and no empty chunks.
- Fixed chunks respect size and overlap; recursive chunks respect size, keep word order and prefer paragraph
  boundaries; structure-aware chunks never cross a heading and carry their section path.
- A sentence window shows neighbours without reaching into another section; parent-child shows the whole section;
  semantic chunking breaks between topics and honours the size cap.
- The heading parser ignores `#` comments inside code fences.
- Every question's fact exists in the document and its section label matches the parser.
- The metrics behave: rank and miss handling, `k` limiting hits, and a single whole-document chunk always scores
  a hit, which sanity-checks the measure.

## Observed so far
No results recorded yet. Run the notebook top to bottom and put the comparison table in `results/`.

## Limits of the experiment
One fictional document, 19 questions and an answer-containment measure. That can show how strategies behave but not
which is best. Counts are reported as hits out of 19 for that reason. On a document this small, hit@3 can reach the ceiling (19/19) for most strategies, so
    read hit@1, MRR and the context-words column too. A fair comparison needs a larger golden set
(05.02) and an end-to-end answer check (03.08).

## Run locally
```powershell
uv sync --all-packages
uv run pytest modules/03-rag/03-chunking-strategies
# notebook: see INSTALL.md and docs/qdrant-local-setup.md
```
