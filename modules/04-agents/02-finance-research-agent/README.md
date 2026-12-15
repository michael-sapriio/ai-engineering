# NN.02 Finance research agent: FinBot, a multi-tool agent

**Status:** Exposure complete. The four research tools and the system prompt are implemented with
offline tests. The quality of FinBot's briefs is **not evaluated yet**.
**Last verified:** 2026-12-15

## Question this sub-module answers
How do you give an agent several real data sources and a strict output format, and why can it not
answer a follow-up question yet?

## What is in this folder
| Path | Purpose |
|---|---|
| `notebooks/01_finbot_walkthrough.ipynb` | Build FinBot with `create_agent`, run a brief, then show the follow-up failing |
| `notebooks/.env.example` | Copy to `notebooks/.env`; `GROQ_API_KEY` required, `SERPAPI_API_KEY` optional |
| `src/finance_research_agent/research.py` | Fundamentals and news (Yahoo Finance), Wikipedia, Google News (SerpAPI); every source injectable |
| `src/finance_research_agent/prompts.py` | FinBot system prompt (rules and output format) plus today's date |
| `src/finance_research_agent/settings.py` | Reads keys from the environment / `notebooks/.env`; never prompts at runtime |
| `src/finance_research_agent/lc_tools.py` | The research functions as LangChain tools |
| `src/finance_research_agent/agent.py` | `build_finance_agent`, `ask` |
| `src/finance_research_agent/llm.py` | Groq chat model factory (`langchain-groq`) |
| `tests/` | 17 offline tests, no API keys and no network |
| `notes.md` | Concept note, decision record and what the first version got wrong |

`research.py`, `prompts.py` and `settings.py` use only the standard library; each data library
(`yfinance`, `wikipedia`, `requests`) is imported only when no stand-in is passed. The LangChain
tests skip when LangChain is not installed.

## What the tests pin down
- Every source returns a message instead of raising when it fails, so one source cannot end the
  agent loop.
- Yahoo news handles both the nested (current) and flat (older) `yfinance` item shapes, and is
  capped at five headlines.
- Wikipedia summaries are truncated to 1,000 characters, ambiguous titles list their options, and
  missing pages are skipped.
- Google News makes **no request** without a key, sends a timeout, and turns HTTP errors, network
  errors, non-JSON and empty results into messages.
- `SERPAPI_API_KEY` is optional; placeholder values from `.env.example` count as missing.
- The system prompt keeps its rules and ends with today's date.
- *(needs LangChain)* The agent runs both requested tools, then answers; the model receives the
  dated system prompt.
- *(needs LangChain)* Without memory, a follow-up call sends only the new question, so the earlier
  turn is forgotten (the problem NN.03 solves).

## Observed so far
No results recorded yet. The notebook's outputs are empty by design. Run it top to bottom and record
what you see in `results/`.

## Planned (not yet done)
- A fixed set of tickers with a checklist per brief: every number traced to a tool result, every
  field in the output format present, no buy/sell advice.
- Measure how often a brief contains a number no tool returned.

## Run locally
```powershell
uv sync --all-packages
uv run pytest modules/NN-agents/02-finance-research-agent
# notebook: see INSTALL.md (needs langchain, langchain-groq, yfinance, wikipedia, requests, python-dotenv and a GROQ_API_KEY)
```

> FinBot's output is for learning purposes, not investment advice.
