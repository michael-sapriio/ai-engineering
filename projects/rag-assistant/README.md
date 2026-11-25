# rag-assistant

Retrieval-augmented assistant with citations and retrieval metrics

## Problem
TBD

## Architecture
![architecture](../../docs/architecture/rag-assistant.png)

## Results
| Metric | Value |
|---|---|
| Quality (task-specific) | TBD |
| p95 latency | TBD |
| Cost per query | TBD |

## Run locally
```bash
# From repo root (build context needs libs/)
docker compose -f projects/rag-assistant/docker-compose.yml up --build
```

## Design decisions
See `docs/adr/`.

## Limitations and next steps
TBD
