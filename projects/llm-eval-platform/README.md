# llm-eval-platform

Evaluation platform with golden sets and regression runs

## Problem
TBD

## Architecture
![architecture](../../docs/architecture/llm-eval-platform.png)

## Results
| Metric | Value |
|---|---|
| Quality (task-specific) | TBD |
| p95 latency | TBD |
| Cost per query | TBD |

## Run locally
```bash
# From repo root (build context needs libs/)
docker compose -f projects/llm-eval-platform/docker-compose.yml up --build
```

## Design decisions
See `docs/adr/`.

## Limitations and next steps
TBD
