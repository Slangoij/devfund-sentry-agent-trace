"""Sentry Agent Tracing setup and span helpers (manual instrumentation, SDK 3.x).

Span hierarchy follows the Sentry docs:
    invoke_agent <agent>   (gen_ai.invoke_agent)
      |- chat <model>      (gen_ai.chat)          one per model request
      |- execute_tool <t>  (gen_ai.execute_tool)  one per tool run
"""
from __future__ import annotations

import contextlib
import json
import os
from typing import Any, Iterator

import sentry_sdk
from sentry_sdk.transport import Transport

AGENT_NAME = "contest-scout"
LOCAL_DSN = "https://publickey@o0.ingest.sentry.io/0"  # never contacted: the transport below captures locally


class CapturingTransport(Transport):
    """Keeps every envelope item in memory instead of sending it (tests and offline demo)."""

    def __init__(self, options: dict | None = None) -> None:
        super().__init__(options)
        self.items: list[tuple[str, Any]] = []

    def capture_envelope(self, envelope) -> None:
        for item in envelope.items:
            self.items.append((item.type, item.payload.json))

    def flush(self, timeout, callback=None) -> None:  # noqa: D401
        return None

    def kill(self) -> None:
        return None

    def spans(self) -> list[dict]:
        sentry_sdk.flush()
        out: list[dict] = []
        for kind, payload in self.items:
            if kind == "span" and isinstance(payload, dict):
                out.extend(payload.get("items", []))
        return out


def init_tracing(dsn: str | None = None, capture: CapturingTransport | None = None) -> str:
    """Initialise Sentry. Returns 'sentry' (real DSN), 'local-capture' or 'disabled'."""
    dsn = dsn or os.environ.get("SENTRY_DSN")
    data_collection = {"gen_ai": {"inputs": True, "outputs": True}}
    if capture is not None:
        sentry_sdk.init(dsn=dsn or LOCAL_DSN, traces_sample_rate=1.0,
                        data_collection=data_collection, auto_enabling_integrations=False,
                        transport=capture)
        return "local-capture"
    if dsn:
        sentry_sdk.init(dsn=dsn, traces_sample_rate=1.0, data_collection=data_collection,
                        auto_enabling_integrations=False,
                        environment=os.environ.get("SENTRY_ENVIRONMENT", "demo"))
        return "sentry"
    return "disabled"


def set_conversation(conversation_id: str) -> None:
    import sentry_sdk.ai

    sentry_sdk.ai.set_conversation_id(conversation_id)


def _j(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, default=str)


@contextlib.contextmanager
def agent_span(task: str, variant: str) -> Iterator[Any]:
    attrs = {
        "sentry.op": "gen_ai.invoke_agent",
        "gen_ai.operation.name": "invoke_agent",
        "gen_ai.agent.name": AGENT_NAME,
        "gen_ai.pipeline.name": "contest-check",
        "gen_ai.input.messages": _j([{"role": "user", "parts": [{"type": "text", "content": task}]}]),
        "app.variant": variant,
    }
    with sentry_sdk.start_span(name=f"invoke_agent {AGENT_NAME}", attributes=attrs) as span:
        yield span


@contextlib.contextmanager
def chat_span(model: str, provider: str, system: str, messages: list[dict], tools: list[dict]) -> Iterator[Any]:
    attrs = {
        "sentry.op": "gen_ai.chat",
        "gen_ai.operation.name": "chat",
        "gen_ai.agent.name": AGENT_NAME,
        "gen_ai.provider.name": provider,
        "gen_ai.request.model": model,
        "gen_ai.system_instructions": system,
        "gen_ai.tool.definitions": _j(tools),
        "gen_ai.input.messages": _j(messages),
    }
    with sentry_sdk.start_span(name=f"chat {model}", attributes=attrs) as span:
        yield span


def finish_chat(span: Any, *, model: str, input_tokens: int, output_tokens: int,
                output_message: dict, finish_reason: str) -> None:
    span.set_attribute("gen_ai.response.model", model)
    span.set_attribute("gen_ai.usage.input_tokens", int(input_tokens))
    span.set_attribute("gen_ai.usage.output_tokens", int(output_tokens))
    span.set_attribute("gen_ai.usage.total_tokens", int(input_tokens) + int(output_tokens))
    span.set_attribute("gen_ai.output.messages", _j([output_message]))
    span.set_attribute("gen_ai.response.finish_reasons", _j([finish_reason]))


@contextlib.contextmanager
def tool_span(name: str, description: str, arguments: dict) -> Iterator[Any]:
    attrs = {
        "sentry.op": "gen_ai.execute_tool",
        "gen_ai.operation.name": "execute_tool",
        "gen_ai.agent.name": AGENT_NAME,
        "gen_ai.tool.name": name,
        "gen_ai.tool.description": description,
        "gen_ai.tool.call.arguments": _j(arguments),
    }
    with sentry_sdk.start_span(name=f"execute_tool {name}", attributes=attrs) as span:
        yield span


def tool_ok(span: Any, result: Any) -> None:
    text = result if isinstance(result, str) else _j(result)
    span.set_attribute("gen_ai.tool.call.result", text)
    span.set_attribute("app.result_chars", len(text))


def tool_failed(span: Any, exc: BaseException) -> None:
    span.status = "error"
    span.set_attribute("sentry.status.message", repr(exc))
    span.set_attribute("error.type", type(exc).__name__)
