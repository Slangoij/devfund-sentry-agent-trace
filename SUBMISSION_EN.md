# DEV submission draft (English). Publish this one: non-English posts are not eligible for prizes.
# Replace every <<...>> with real values from your own Sentry project BEFORE publishing. Verify every claim against the actual run; revise or remove claims the traces do not support.

```text
---
title: I traced a contest-rules agent with Sentry and cut its tokens by <<X>>%
published: false
tags: devchallenge, sentrychallenge
---

*This is a submission for the [Sentry Agent Tracing Challenge](https://dev.to/challenges/sentry-2026-12-02)*

## What I Built
contest-scout is a small Python agent for developers who enter contests. Given a list of contests it reads each
one's official rules and answers three things: can I enter from my country, who owns the IP, and how many days
are left. It has three tools (`search_contests`, `fetch_rules`, `check_deadline`) and runs on <<model name>>
through the Anthropic SDK with a plain tool-use loop (no framework). I wrote two versions on purpose, a naive one
and a fixed one, so the traces could show what changed.

## Demo
<<link to a screen recording of `python -m scout_trace.demo --model anthropic` and the Sentry trace view>>

## Code
<<optional public repository link>>

## How I Traced My Agent with Sentry
I used the Sentry Python SDK 3.1.0 with manual instrumentation, so it does not depend on a model library.
`sentry_sdk.init(traces_sample_rate=1.0, data_collection={"gen_ai": {"inputs": True, "outputs": True}})`.
Each run is one `gen_ai.invoke_agent` span. Every model request is a child `gen_ai.chat` span with
`gen_ai.usage.input_tokens` and `gen_ai.usage.output_tokens`. Every tool run is a child `gen_ai.execute_tool`
span, and a failed tool sets the span status to `error` with `error.type`. Each run also sets a conversation id
so the Conversations view can replay it. In Sentry I used Dashboards -> AI Agents (Overview, Models, Tools) and
the AI Spans view.

## What the Traces Showed
**Performance.** The naive run took <<N>> model requests, <<N>> tool calls, <<N>> tokens and about $<<X>>.
The Models view showed input tokens per request climbing from <<A>> to <<B>>.

**What went wrong.** Two things. First, `fetch_rules` returned the whole rules document (about 3,000 characters)
for every contest and all of it stayed in the history, so each later model request paid for it again.
Second, the Tools view showed `check_deadline` failing <<N>> times with `ValueError`: the tool only parsed ISO
dates, but the synthetic fixtures include dates like `12/27/2026 11:59 PM PST`. <<Describe the actual model's
retry behavior and its effect on the answer, supported by the trace.>>

**How I fixed it.** `fetch_rules` now returns only the clauses the question needs, and `check_deadline` accepts
the date formats that appear in real rules and gives a clear error otherwise.
After the fix: <<N>> tool errors, <<N>> tokens (<<X>>% fewer), <<describe deadline results>>.

## Traces and Screenshots
<<screenshot: AI Agents overview for both runs>>
<<screenshot: trace waterfall of the naive run with the red check_deadline spans>>
<<screenshot: Models view, input tokens per request, naive vs fixed>>
<<screenshot: trace waterfall of the fixed run>>

## Bonus
<<Describe any Conversations or Tools findings verified in Sentry, or remove this optional section.>>
```

Note for the publisher (not part of the post): numbers from the offline simulator in this repository
(13,058 -> 2,879 tokens, 4 -> 0 tool errors) come from a rule-based stand-in, not an LLM. Do not publish them as results.
