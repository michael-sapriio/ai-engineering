# AI Engineering

A production-minded portfolio covering the full lifecycle of AI systems: LLM fundamentals, RAG, agents,
evaluation, serving, observability, and security. Built to run locally (no GPU, 32 GB RAM) with hosted APIs as an optional switch.

## How the repo is organised

| Layer | Folder | Purpose |
|---|---|---|
| Curriculum | `modules/` | One concept per module, with a decision note and a measured result |
| Portfolio | `projects/` | Self-contained, deployable systems with evals, CI, and architecture docs |
| Shared code | `libs/` | Reusable components promoted from modules and consumed by projects |
| Docs | `docs/` | Architecture diagrams, ADRs, threat models, roadmap |

Code flows one way: `modules/` -> `libs/` -> `projects/`. Projects never import from `modules/`.

## Module progress

| # | Module | Status | Headline result |
|---|---|---|---|
| 00 | Foundations | Planned | - |
| 01 | LLM fundamentals | In progress | - |
| 02 | Structured outputs | Planned | - |
| 03 | RAG | In progress | - |
| 04 | Agents | Planned | - |
| 05 | Evaluation | Planned | - |
| 06 | Fine-tuning and local models | Planned | - |
| 07 | Serving | Planned | - |
| 08 | Observability and LLMOps | Planned | - |
| 09 | Security and governance | Planned | - |

## Featured projects

| Project | Problem | Key metrics |
|---|---|---|
| `projects/rag-assistant` | TBD | TBD |
| `projects/agentic-workflow` | TBD | TBD |
| `projects/llm-eval-platform` | TBD | TBD |
| `projects/ai-security-redteam` | TBD | TBD |

## Quickstart

```bash
git clone https://github.com/<your-username>/ai-engineering.git
cd ai-engineering
uv sync --all-packages
uv run pytest
uv run ruff check .
```

## Conventions

- Python 3.11+, type hints, `ruff` for lint and format, `pytest` for tests.
- Every module and project records decisions in `docs/adr/` with tradeoffs named.
- Secrets live in `.env` (never committed). Copy `.env.example` to start.
- Small sample data only in `data/`; larger data via download scripts.

## Licence

MIT. See `LICENSE`.
