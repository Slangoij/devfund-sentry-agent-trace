# scout-trace

A small agent (`contest-scout`) that reads contest rules and answers "can I enter, what are the IP terms,
how many days are left?". It is built to be **debugged with Sentry Agent Tracing**: every model request, tool
call and token count is sent as `gen_ai.*` spans, and the repository ships a flawed variant (`naive`) and a
fixed variant (`fixed`) so the traces show what went wrong and what the fix changed.

Started on 2026-12-13 (inside the Sentry Agent Tracing Challenge entry period). Independent code base.

## What the traces are meant to show
| Problem seen in `naive` traces | Cause | Fix in `fixed` |
|---|---|---|
| `check_deadline` spans end in `error` (`ValueError`) and the model retries the same call | the tool parses ISO dates only; real rules use `12/27/2026 11:59 PM PST`, `Jan 4, 2027` | tolerant parser, clear error message |
| input tokens grow every step (`gen_ai.usage.input_tokens` of each `chat` span) | `fetch_rules` returns the whole rule document and it stays in the history | return only the `KEY` clauses |

## Run
```bash
python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'
.venv/bin/python -m pytest -q                       # 25 tests
PYTHONPATH=src .venv/bin/python -m scout_trace.demo # offline simulator, spans captured locally
```
With real services (this is what produces the screenshots for the post):
```bash
# DeepSeek Anthropic-compatible endpoint (used for the submission run)
source ~/.sentry-dsn
PYTHONPATH=src .venv/bin/python -m scout_trace.demo --model deepseek --out artifacts/real-demo-summary.json

# Or Anthropic directly
PYTHONPATH=src .venv/bin/python -m scout_trace.demo --model anthropic --out artifacts/real-demo-summary.json
```
In Sentry open Dashboards -> AI Agents (Overview, Models, Tools), the AI Spans view of a trace, and Conversations
(each run sets `gen_ai.conversation.id` to `demo-naive` / `demo-fixed`).

## Honest limits
* The offline simulator (`SimModel`) is a deterministic policy, not an LLM. Its token counts are estimated
  (4 characters per token) from the real size of the messages. Numbers from it are for tests and a dry run,
  **not** for the submission post. Use `--model anthropic` for real numbers.
* Without `SENTRY_DSN` nothing is sent to Sentry; spans are captured in memory (`CapturingTransport`).
* Rule documents in `data/` are synthetic fixtures, not real contests. Cost is an estimate from assumed prices.
* Instrumentation is manual (SDK 3.1.0) so it works for any model backend; follows the Sentry manual-instrumentation page.

## Layout
`src/scout_trace/tracing.py` span helpers and Sentry init - `agent.py` loop - `tools.py` tools and the two variants -
`models.py` simulator and Anthropic adapter - `demo.py` comparison run - `tests/` - `artifacts/` last demo and test logs.
