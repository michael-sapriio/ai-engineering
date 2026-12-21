# LangGraph Basics: A Login Loop and a Guarded Q&A Bot

An introduction to LangGraph's core pieces (state, nodes, edges and conditional edges) through two small graphs:

1. **Login loop**: a cyclic graph that asks for credentials, checks them, and retries up to a limit.
2. **Guarded Q&A bot**: validates a question, looks for supporting context, and calls an LLM on Groq only when there is something to base an answer on.

## Contents

| File | Purpose |
|---|---|
| `langgraph_101.ipynb` | The notebook |
| `tests/test_langgraph_101.py` | Runs the notebook's code offline with a fake LLM and scripted input |
| `.env.example` | Template for `GROQ_API_KEY` |

## Setup

From the repo root:

```bash
uv add langgraph langchain-groq python-dotenv
```

Copy `.env.example` to `.env` and add your [Groq API key](https://console.groq.com/keys). Then open the notebook and run it top to bottom.

The login run asks for a password. The right one is `secure_password`; enter a few wrong ones first to see the retry loop.

## Checks

From this folder:

```bash
uv run pytest .
uv run ruff check .
uv run ruff format --check .
```

The tests need no API key and make no network calls.

## Further reading

- [LangGraph documentation](https://docs.langchain.com/oss/python/langgraph/overview)
- I first studied these concepts in IBM Skills Network's *LangGraph 101* lab. The text, code and diagrams here are my own version.
