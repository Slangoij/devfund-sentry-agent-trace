# DEV submission draft (English). Publish this one: non-English posts are not eligible for prizes.
# Ready to paste into https://dev.to/new (tags: devchallenge, sentrychallenge). All links point to the public repo.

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
- [Watch / download the 34-second 1080p walkthrough video (MP4)](https://github.com/Slangoij/devfund-sentry-agent-trace/blob/master/artifacts/demo-video.mp4) ([direct MP4 file](https://raw.githubusercontent.com/Slangoij/devfund-sentry-agent-trace/master/artifacts/demo-video.mp4)) — shows the live `deepseek-chat` terminal run, the naive and fixed Sentry trace waterfalls, and the before/after comparison.

## Code
- [Slangoij/devfund-sentry-agent-trace](https://github.com/Slangoij/devfund-sentry-agent-trace)

## How I Traced My Agent with Sentry
I used the Sentry Python SDK 3.1.0 with manual instrumentation, so it does not depend on a model library:
`sentry_sdk.init(traces_sample_rate=1.0, data_collection={"gen_ai": {"inputs": True, "outputs": True}}, auto_enabling_integrations=False)`.
Disabling auto-enabling integrations prevented the built-in Anthropic integration from emitting duplicate
`gen_ai.chat` spans alongside my manual spans. Each run opens an isolated Sentry scope with its own trace id
and one `gen_ai.invoke_agent` span. Every model request is a child `gen_ai.chat` span with
`gen_ai.provider.name`, `gen_ai.request.model`, `gen_ai.usage.input_tokens`, and `gen_ai.usage.output_tokens`.
Every tool run is a child `gen_ai.execute_tool` span, and a failed tool sets the span status to `error` with
`error.type` and calls `sentry_sdk.capture_exception`. Each run also sets a conversation id (`demo-naive` /
`demo-fixed`) to group related spans. In Sentry (`Explore -> Traces`), I verified both trace waterfalls
directly—checking total span counts (16 spans / 1 issue vs 13 spans / 0 issues), individual `gen_ai.chat`
token/prompt details, and `gen_ai.execute_tool` inputs and errors.

## What the Traces Showed
**Performance.** On `deepseek-chat`, the naive run (`trace_id: 3b08ced53b8b4f7092f1e761d613e79e`) took 4 model
requests, 11 tool calls, 3,916 total tokens (3,264 input / 652 output), and 3.73 seconds across 16 spans.
Measured input tokens per model request were 188, 238, 2,622, and 216 (with a sharp spike to 2,622 right
after `fetch_rules` returned the full synthetic rule documents). Exact billing cost is omitted because DeepSeek
applies cache-hit and peak/off-peak pricing tiers.

**What went wrong.** First, `fetch_rules` returned entire synthetic rule documents, causing the third model
request's input tokens to jump from 238 to 2,622. Second, `check_deadline` failed twice (`ValueError`) on
non-ISO dates (`12/27/2026 11:59 PM PST` and `Jan 4, 2027`) because the naive parser only accepted `YYYY-MM-DD`.
The trace waterfall flagged both failed `check_deadline` spans in red and showed `deepseek-chat` recovering by
normalizing both dates to ISO format (`2026-12-27` and `2027-01-04`) and calling `check_deadline` again, which
added 1 extra model turn and 2 extra tool calls.

**How I fixed it.** `fetch_rules` now returns only the `KEY` clauses needed for the question, and
`check_deadline` parses the date formats found in the rules while returning a clear error otherwise.
After the fix (`trace_id: c9af43ef54dc4305bb7b2fb34e88b481`): 0 tool errors, 3 model requests, 9 tool calls
across 13 spans, 1,299 total tokens (767 input / 532 output; 67% fewer total tokens, with per-step input tokens
of 188, 245, and 334), and 2.60 seconds (30% faster). All four contest deadlines were computed on the first
attempt with no retries.

## Traces and Screenshots
![Naive run Sentry trace waterfall (3.73s, 16 spans, 1 issue, two red check_deadline errors and retries)](https://raw.githubusercontent.com/Slangoij/devfund-sentry-agent-trace/master/docs/images/sentry-naive-waterfall.png)
*Naive run (`3b08ced53b8b4f7092f1e761d613e79e`): 3.73s, 16 spans, 1 issue — two red `check_deadline` error spans trigger an extra model turn and retry calls.*

![Fixed run Sentry trace waterfall (2.60s, 13 spans, 0 issues, all check_deadline calls succeeding on first try)](https://raw.githubusercontent.com/Slangoij/devfund-sentry-agent-trace/master/docs/images/sentry-fixed-waterfall.png)
*Fixed run (`c9af43ef54dc4305bb7b2fb34e88b481`): 2.60s, 13 spans, 0 issues — all four `check_deadline` calls succeed on the first attempt with 67% fewer total tokens.*
```

Note for the publisher (not part of the post): all numbers above come from the real `deepseek-chat` run saved in `artifacts/real-demo-summary.json` (not from the offline simulator). Verify that both trace IDs appear in your Sentry project before publishing.
