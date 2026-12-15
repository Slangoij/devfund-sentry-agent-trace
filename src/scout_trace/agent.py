"""The agent loop. Every model request and tool run is wrapped in a Sentry gen_ai span."""
from __future__ import annotations

import json
import time
import uuid
from dataclasses import dataclass, field

import sentry_sdk

from . import tools, tracing
from .models import SYSTEM_PROMPT, Model

# Assumed list price in USD per million tokens, used only for the cost estimate attribute.
PRICE_IN_PER_MTOK = 3.0
PRICE_OUT_PER_MTOK = 15.0
MAX_STEPS = 8


@dataclass
class RunResult:
    variant: str
    answer: str
    steps: int = 0
    tool_calls: int = 0
    tool_errors: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd_est: float = 0.0
    duration_s: float = 0.0
    unknown_deadlines: int = 0
    step_input_tokens: list[int] = field(default_factory=list)
    trace_id: str = ""

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens

    def as_dict(self) -> dict:
        d = {k: getattr(self, k) for k in ("variant", "steps", "tool_calls", "tool_errors", "input_tokens",
                                           "output_tokens", "cost_usd_est", "duration_s", "unknown_deadlines",
                                           "step_input_tokens", "trace_id")}
        d["total_tokens"] = self.total_tokens
        d["answer"] = self.answer
        return d


def run_agent(task: str, model: Model, variant: str, conversation_id: str | None = None) -> RunResult:
    if variant not in ("naive", "fixed"):
        raise ValueError("variant must be 'naive' or 'fixed'")
    with sentry_sdk.isolation_scope() as scope:
        scope.set_new_propagation_context()
        return _run_agent_in_scope(task, model, variant, conversation_id)


def _run_agent_in_scope(task: str, model: Model, variant: str, conversation_id: str | None) -> RunResult:
    tracing.set_conversation(conversation_id or f"conv-{uuid.uuid4().hex[:12]}")
    messages: list[dict] = [{"role": "user", "content": task}]
    result = RunResult(variant=variant, answer="")
    started = time.perf_counter()

    with tracing.agent_span(task, variant) as agent_span:
        result.trace_id = getattr(agent_span, "trace_id", "") or ""
        agent_span.set_attribute("gen_ai.system_instructions", SYSTEM_PROMPT)
        agent_span.set_attribute("gen_ai.tool.definitions", json.dumps(tools.TOOL_DEFS))
        for _ in range(MAX_STEPS):
            result.steps += 1
            with tracing.chat_span(model.name, model.provider, SYSTEM_PROMPT, messages, tools.TOOL_DEFS) as span:
                reply = model.respond(SYSTEM_PROMPT, messages, tools.TOOL_DEFS)
                tracing.finish_chat(span, model=reply.model, input_tokens=reply.input_tokens,
                                    output_tokens=reply.output_tokens, output_message=reply.raw_output_message,
                                    finish_reason=reply.finish_reason)
            result.input_tokens += reply.input_tokens
            result.output_tokens += reply.output_tokens
            result.step_input_tokens.append(reply.input_tokens)
            if not reply.tool_calls:
                result.answer = reply.text
                break
            messages.append({"role": "assistant", "content": reply.text,
                             "tool_calls": [{"id": c.id, "name": c.name, "arguments": c.arguments}
                                            for c in reply.tool_calls]})
            for call in reply.tool_calls:
                result.tool_calls += 1
                content, is_error = _run_one(call.name, call.arguments, variant)
                result.tool_errors += int(is_error)
                messages.append({"role": "tool", "tool": call.name, "arguments": call.arguments,
                                 "call_id": call.id, "content": content, "is_error": is_error})
        else:
            result.answer = "(stopped: step limit reached)"

        result.duration_s = round(time.perf_counter() - started, 4)
        result.cost_usd_est = round(result.input_tokens * PRICE_IN_PER_MTOK / 1e6
                                    + result.output_tokens * PRICE_OUT_PER_MTOK / 1e6, 6)
        result.unknown_deadlines = result.answer.count("unknown")
        agent_span.set_attribute("gen_ai.output.messages", json.dumps(
            [{"role": "assistant", "parts": [{"type": "text", "content": result.answer}]}], ensure_ascii=False))
        agent_span.set_attribute("gen_ai.usage.input_tokens", result.input_tokens)
        agent_span.set_attribute("gen_ai.usage.output_tokens", result.output_tokens)
        agent_span.set_attribute("gen_ai.usage.total_tokens", result.total_tokens)
        agent_span.set_attribute("app.steps", result.steps)
        agent_span.set_attribute("app.tool_calls", result.tool_calls)
        agent_span.set_attribute("app.tool_errors", result.tool_errors)
        agent_span.set_attribute("app.cost_usd_est", result.cost_usd_est)
        agent_span.set_attribute("app.unknown_deadlines", result.unknown_deadlines)
    return result


def _run_one(name: str, arguments: dict, variant: str) -> tuple[str, bool]:
    desc = next((d["description"] for d in tools.TOOL_DEFS if d["name"] == name), "")
    with tracing.tool_span(name, desc, arguments) as span:
        try:
            out = tools.run_tool(name, arguments, variant)
        except Exception as exc:  # the error goes back to the model, and onto the span
            tracing.tool_failed(span, exc)
            sentry_sdk.capture_exception(exc)
            return f"{type(exc).__name__}: {exc}", True
        text = out if isinstance(out, str) else json.dumps(out, ensure_ascii=False)
        tracing.tool_ok(span, text)
        return text, False
