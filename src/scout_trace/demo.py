"""Runs the naive and the fixed agent on the same task and prints a comparison.

  python -m scout_trace.demo                 # offline simulator; traces captured locally unless SENTRY_DSN is set
  ANTHROPIC_API_KEY=... SENTRY_DSN=... python -m scout_trace.demo --model anthropic
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import sentry_sdk

from . import tracing
from .agent import run_agent
from .models import AnthropicModel, SimModel

TASK = ("Which of these AI developer contests can I enter from South Korea, "
        "what are the IP terms, and how many days are left for each?")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=["sim", "anthropic"], default="sim")
    ap.add_argument("--out", default="artifacts/demo-summary.json")
    args = ap.parse_args()

    capture = None if os.environ.get("SENTRY_DSN") else tracing.CapturingTransport()
    mode = tracing.init_tracing(capture=capture)
    model = AnthropicModel() if args.model == "anthropic" else SimModel()
    print(f"[tracing] mode={mode}  model={model.name} ({model.provider})")
    if mode == "local-capture":
        print("[tracing] SENTRY_DSN is not set: spans are captured in memory only and NOT sent to Sentry.")

    runs = {v: run_agent(TASK, model, v, conversation_id=f"demo-{v}") for v in ("naive", "fixed")}
    sentry_sdk.flush()
    for v, r in runs.items():
        print(f"\n== {v} ==  steps={r.steps} tool_calls={r.tool_calls} tool_errors={r.tool_errors} "
              f"tokens={r.total_tokens} (in {r.input_tokens} / out {r.output_tokens}) "
              f"cost~${r.cost_usd_est} unknown_deadlines={r.unknown_deadlines}")
        print(r.answer)
    n, f = runs["naive"], runs["fixed"]
    print(f"\ntokens {n.total_tokens} -> {f.total_tokens} ({1 - f.total_tokens / n.total_tokens:.0%} fewer); "
          f"tool errors {n.tool_errors} -> {f.tool_errors}; tool calls {n.tool_calls} -> {f.tool_calls}")
    spans = capture.spans() if capture else []
    summary = {"mode": mode, "model": model.name, "captured_spans": len(spans),
               "runs": {v: r.as_dict() for v, r in runs.items()}}
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"[summary] {out}  (captured spans: {len(spans)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
