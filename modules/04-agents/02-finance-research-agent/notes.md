# Finance research agent: concept note

## Concept
An agent is only as good as its tools and its instructions. FinBot has four tools, each a different
kind of source, and a system prompt that sets rules before format:

1. **Fundamentals** (Yahoo Finance): numbers the brief must not invent.
2. **Company news** (Yahoo Finance): recent headlines for one ticker.
3. **Background** (Wikipedia): what the company is and does.
4. **Market news** (Google News through SerpAPI): the last 24 hours, beyond one ticker.

The prompt says: gather data before analysing, never fabricate, report failed tools, follow the
format, give no advice. Each call to the agent is independent, so it has no memory of earlier calls.

## Decision record
| Decision | Options | Chosen | Tradeoff accepted |
|---|---|---|---|
| Tool failures | Raise, or return a message | Return a short message | The model must notice and report it; the prompt asks it to |
| Data sources in tests | Live APIs, or injected stand-ins | Injected (`ticker_factory`, `wiki`, `http_get`) | Tests do not catch API format changes; a live smoke test is still needed |
| Google News without a key | Fail at start-up, or degrade | Degrade: the tool reports itself unavailable | A brief may silently lack market news; the notebook prints whether search is enabled |
| Date in the prompt | Let the model guess, or append today's date | Append it | The prompt changes daily, which slightly reduces prompt caching |
| HTTP timeout | None, or 20 seconds | 20 seconds | A slow but valid response after 20 s is lost |

## What the first version got wrong
- Keys were typed in at runtime with `getpass`.
- The tools could only be tested by calling the real APIs, so there were no tests.
- The prompt asked for "Data As Of: [DATE]" but the model was never told the date.

## What I would do differently
_Fill in after the evaluation is run._
