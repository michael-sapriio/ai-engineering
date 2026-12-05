# Chunking strategies: concept note

## Concept
Retrieval works on chunks, so the chunk boundaries decide what can be found and what the model can read. Two
forces pull in opposite directions: small chunks match a question precisely but lose their surroundings, and
large chunks keep the context but blur the match and cost more tokens.

A chunk has three texts, and several strategies are really about how they differ:
- the **stored** text (what is retrieved),
- the **embedded** text (what is turned into a vector, for example with the section path added),
- the **shown** text (what the model reads, for example the whole parent section).

## Strategies in this sub-module
| Strategy | What it does | Hypothesis to test |
|---|---|---|
| Fixed size (+ overlap) | Cut every N words | Cuts through tables, commands and sentences; overlap reduces but does not remove this |
| Recursive | Biggest natural boundary that fits, then merge | Keeps paragraphs and sentences intact more often than fixed size |
| Sentence window | Embed a sentence, show its neighbours | Helps when the answer sits next to the keyword; shows more text |
| Structure aware (+ header) | Cut inside sections; optionally embed the section path | Needs headings; the header may help short, ambiguous chunks |
| Parent-child | Embed small pieces, show the section | Precise matching with full context; shows the most text |
| Semantic | Break where neighbouring sentences differ most | Follows topic changes; costs an embedding pass before indexing |

The hypotheses are things to measure, not conclusions. A list of "best for / breaks on" per strategy that circulates
in course material is a useful set of hypotheses, and no more than that until it is tested on your own data.

## Decision record
| Decision | Options | Chosen | Tradeoff accepted |
|---|---|---|---|
| Measure | Answer-containment, or an LLM judge | Answer-containment | Cheap and checkable, but it cannot tell whether the model uses the fact correctly |
| Cost visibility | Report quality only, or also context size | Both | Strategies that return more text look better, so the cost is shown next to the score |
| Corpus | A real document, or a written one | A fictional handbook | Safe to publish and designed to include awkward content, but not representative of real documents |
| Report format | Percentages, or hits out of N | Hits out of 19 | Looks less precise, which is accurate for a set this small |
    | Ceiling effect | Harder questions now, or a larger set later | Larger set later (05.02) | On one short document, hit@3 can reach 19/19 for most strategies, so hit@1, MRR and context size carry the signal |
| Sentence splitter | A library, or a plain rule | A plain rule | Splits wrongly on abbreviations and numbered lists (see the docstring) |
| Encoder duplicate | Copy the offline test encoder, or share it | Copy | The same class exists in 01-rag-anatomy; promote to `libs/` when a shared encoder is worth a refactor |

## What I would do differently
_Fill in after the notebook is run on a real embedding model._
