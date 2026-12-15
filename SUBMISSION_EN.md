# DEV submission draft (English). Publish this one: non-English posts are not eligible for prizes.
# Replace the remaining <<...>> placeholders (video link, screenshots, and Sentry UI views you confirmed in your browser) BEFORE publishing.

```text
---
title: Debugging a contest-rules agent with Sentry
published: false
tags: devchallenge, sentrychallenge
---

*This is a submission for the [Sentry Agent Tracing Challenge](https://dev.to/challenges/sentry-2026-12-02)*

## What I Built
contest-scout is a small Python agent prototype for developers who enter contests. It uses synthetic contest
rules to answer three questions: can I enter from my country, who owns the IP, and how many days are left?
It has three tools (`search_contests`, `fetch_rules`, `check_deadline`) and runs on `deepseek-chat`
through the Anthropic Python SDK (`https://api.deepseek.com/anthropic`) with a plain tool-use loop (no framework).
I wrote two versions on purpose, a naive one and a fixed one, so the traces could show what changed.

## Demo
<<link to a screen recording of `python -m scout_trace.demo --model deepseek` and the Sentry trace views>>

## Code
<<optional public repository link; remove this section if not publishing the repo>>

## How I Traced My Agent with Sentry
I used the Sentry Python SDK 3.1.0 with manual instrumentation, so it does not depend on a model library.
`sentry_sdk.init(traces_sample_rate=1.0, data_collection={"gen_ai": {"inputs": True, "outputs": True}})`.
Each run opens an isolated Sentry scope with its own trace id and one `gen_ai.invoke_agent` span. Every model
request is a child `gen_ai.chat` span with `gen_ai.provider.name`, `gen_ai.request.model`,
`gen_ai.usage.input_tokens`, and `gen_ai.usage.output_tokens`. Every tool run is a child `gen_ai.execute_tool`
span, and a failed tool sets the span status to `error` with `error.type` and calls `sentry_sdk.capture_exception`.
Each run also sets a conversation id (`demo-naive` / `demo-fixed`) to group related spans.
<<Describe only the Sentry views you confirmed in your project (e.g., AI Agents overview, trace waterfall, Models).>>

## What the Traces Showed
**Performance.** On `deepseek-chat`, the naive run (`trace_id: 028e0f8011b942afa17674ff6fa3cdd1`) took 5 model
requests, 11 tool calls, 4,198 total tokens (3,463 input / 735 output), and 3.86 seconds.
Measured input tokens per model request were 188, 238, 2,597, 207, and 233 (with a sharp spike to 2,597 right
after `fetch_rules` returned the full synthetic rule documents). Exact billing cost is omitted because DeepSeek
applies cache-hit and peak/off-peak pricing tiers.

**What went wrong.** First, `fetch_rules` returned entire synthetic rule documents, causing the third model
request's input tokens to jump from 238 to 2,597. Second, `check_deadline` failed twice (`ValueError`) on
non-ISO dates (`12/27/2026 11:59 PM PST` and `Jan 4, 2027`) because the naive parser only accepted `YYYY-MM-DD`.
The trace showed `deepseek-chat` recovering by normalizing both dates to ISO format (`2026-12-27` and
`2027-01-04`) and calling `check_deadline` again, which added 2 extra model turns and 2 extra tool calls.

**How I fixed it.** `fetch_rules` now returns only the `KEY` clauses needed for the question, and
`check_deadline` parses the date formats found in the rules while returning a clear error otherwise.
After the fix (`trace_id: a670e106e0f442f8bc91ddf9d0e44623`): 0 tool errors, 3 model requests, 9 tool calls,
1,218 total tokens (748 input / 470 output; 71% fewer total tokens, with per-step input tokens of 188, 239,
and 321), and 1.89 seconds (51% faster). All four contest deadlines were computed on the first attempt with
no retries.

## Traces and Screenshots
<<screenshot: Sentry AI Agents overview showing both naive and fixed runs>>
<<screenshot: trace waterfall of the naive run (028e0f8011b942afa17674ff6fa3cdd1) with the two red check_deadline error spans>>
<<screenshot: Models view or chat span comparison showing the 2,597-token spike vs 321-token peak>>
<<screenshot: trace waterfall of the fixed run (a670e106e0f442f8bc91ddf9d0e44623) with 0 errors>>

## Bonus
<<Describe any Conversations (`demo-naive` / `demo-fixed`) or Tools findings confirmed in Sentry, or remove this optional section.>>
```

Note for the publisher (not part of the post): all numbers above come from the real `deepseek-chat` run saved in `artifacts/real-demo-summary.json` (not from the offline simulator). Verify that both trace IDs appear in your Sentry project before publishing.
