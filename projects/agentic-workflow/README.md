# agentic-workflow

Bounded, traced agent workflow with tool use

## Problem
TBD

## Architecture
![architecture](../../docs/architecture/agentic-workflow.png)

## Results
| Metric | Value |
|---|---|
| Quality (task-specific) | TBD |
| p95 latency | TBD |
| Cost per query | TBD |

## Run locally
```bash
# From repo root (build context needs libs/)
docker compose -f projects/agentic-workflow/docker-compose.yml up --build
```

## Design decisions
See `docs/adr/`.

## Limitations and next steps
TBD
