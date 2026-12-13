# Agents 01 · Tool Calling Basics

How an LLM decides to call a tool, who actually runs it, and how LangChain's `create_agent`
automates the call-execute-respond loop. Uses Groq (`openai/gpt-oss-20b`) and Yahoo Finance.

## What you'll learn

- The difference between a plain Python function and a `@tool` (name, description, schema)
- `bind_tools`: the model returns **tool calls**, not results
- Executing tool calls yourself, dispatched by tool name
- `create_agent`: the same loop, handled by the framework

## Structure

```
01_tool_calling_basics/
├── tool_calling_basics.ipynb      # walkthrough notebook
├── src/tool_calling_basics/
│   ├── config.py                  # loads .env (no runtime key prompts)
│   ├── llm.py                     # Groq chat model factory
│   └── tools.py                   # fundamentals + joke tools, execute_tool_calls()
├── tests/                         # offline tests (no network, no API keys)
├── .env.example
└── pyproject.toml
```

## Setup

```bash
uv sync
cp .env.example .env        # add GROQ_API_KEY
```

Open `tool_calling_basics.ipynb` and select the `.venv` kernel.

| Variable | Required | Notes |
|---|---|---|
| `GROQ_API_KEY` | yes | https://console.groq.com/keys |
| `GROQ_MODEL` | no | defaults to `openai/gpt-oss-20b` |

## Checks

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

Tests use a scripted fake chat model and a fake Yahoo Finance ticker, so they run offline
and never spend API credits.
