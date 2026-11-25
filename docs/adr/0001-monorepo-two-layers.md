# ADR 0001: Monorepo with curriculum and portfolio layers

- Status: Accepted

## Context
Need one landing place for hiring managers, shared tooling, and a daily-commit path without burying finished work.

## Options considered
| Option | Pros | Cons |
|---|---|---|
| Many small repos | Each project showcased alone | Fragmented, duplicated tooling, split attention |
| Monorepo, single layer | Simple | Exercises and finished systems get judged by the same bar |
| Monorepo, two layers | Clear signal, shared CI, reuse via libs | Some duplication between module and project |

## Decision
Monorepo with `modules/` (breadth), `projects/` (depth), `libs/` (reuse).

## Tradeoffs accepted
Technique appears once as a module and again inside a project.

## Consequences
Projects must stay self-contained so they can be split into standalone repos later.
