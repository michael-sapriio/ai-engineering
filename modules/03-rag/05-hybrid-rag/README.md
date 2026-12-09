# Hybrid RAG

Dense (MiniLM) + sparse (BM25) retrieval in Qdrant over an FAQ CSV and a Docling-parsed PDF, answered by a Groq LLM.

**Stack:** LangChain, Qdrant, FastEmbed (BM25), sentence-transformers, Docling, Groq

```text
.
├── notebooks/
│   └── hybrid_rag.ipynb     # the walkthrough (committed without outputs)
├── test_notebooks.py        # checks the notebook is valid and clean
├── pyproject.toml           # deps + ruff + pytest config
├── uv.lock
├── .env.example
└── .python-version
```

## Quick start

Requires [uv](https://docs.astral.sh/uv/) (works the same on Windows PowerShell, macOS and Linux).

```bash
uv sync                    # creates .venv from uv.lock (Python 3.12)
cp .env.example .env       # PowerShell: Copy-Item .env.example .env
# put your GROQ_API_KEY in .env  (free key: https://console.groq.com/keys)
uv run jupyter lab         # open notebooks/hybrid_rag.ipynb
```

The notebook asks for the key interactively if `.env` is missing. It needs network access for
the FAQ CSV and PDF (GitHub raw), Hugging Face model weights, Groq API.

## Development

```bash
uv run ruff check .        # lint (notebooks included)
uv run ruff format .       # format
uv run pytest              # notebook hygiene tests
```

Keep notebooks output-free before committing: *Edit → Clear Outputs of All Cells* in Jupyter,
or `uv run jupyter nbconvert --clear-output --inplace notebooks/hybrid_rag.ipynb`.

Dependency changes: `uv add <pkg>` / `uv add --dev <pkg>`, then commit `pyproject.toml` and `uv.lock`.
