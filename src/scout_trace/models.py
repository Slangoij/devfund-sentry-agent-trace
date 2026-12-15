"""Model backends: an offline simulator (no key needed) and a real Anthropic client."""
from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field
from typing import Any, Protocol

SYSTEM_PROMPT = ("You check contest rules for a developer living in South Korea. Use the tools to list contests, "
                 "read each one's rules and compute days left. Answer with one line per contest: eligible or not, "
                 "IP terms, days left.")


@dataclass
class ToolCall:
    id: str
    name: str
    arguments: dict


@dataclass
class ModelReply:
    text: str
    tool_calls: list[ToolCall]
    input_tokens: int
    output_tokens: int
    model: str
    finish_reason: str
    raw_output_message: dict = field(default_factory=dict)


class Model(Protocol):
    name: str
    provider: str

    def respond(self, system: str, messages: list[dict], tools: list[dict]) -> ModelReply: ...


def estimate_tokens(obj: Any) -> int:
    """Rough token estimate (4 characters per token) used by the offline simulator."""
    return math.ceil(len(json.dumps(obj, ensure_ascii=False, default=str)) / 4)


class SimModel:
    """Deterministic stand-in for an LLM. Its policy reacts to tool results (including errors),
    and its token counts are derived from the real size of the messages it is sent."""

    name = "offline-sim-1"
    provider = "offline-sim"

    def respond(self, system: str, messages: list[dict], tools: list[dict]) -> ModelReply:
        input_tokens = estimate_tokens([system, messages, tools])
        calls, text, finish = self._decide(messages)
        out_msg = {"role": "assistant", "parts": (
            [{"type": "text", "content": text}] if text else []) + [
            {"type": "tool_call", "id": c.id, "name": c.name, "arguments": c.arguments} for c in calls]}
        output_tokens = estimate_tokens(out_msg)
        return ModelReply(text, calls, input_tokens, output_tokens, self.name, finish, out_msg)

    # -- policy -----------------------------------------------------------------------------
    def _decide(self, messages: list[dict]) -> tuple[list[ToolCall], str, str]:
        results = [m for m in messages if m["role"] == "tool"]
        by_tool: dict[str, list[dict]] = {}
        for m in results:
            by_tool.setdefault(m["tool"], []).append(m)

        if "search_contests" not in by_tool:
            return [ToolCall("t1", "search_contests", {"query": "AI agent developer contests"})], "", "tool_use"
        contests = json.loads(by_tool["search_contests"][0]["content"])

        fetched = {m["arguments"]["contest_id"] for m in by_tool.get("fetch_rules", []) if not m["is_error"]}
        todo = [c for c in contests if c["id"] not in fetched]
        if todo:
            return [ToolCall(f"f{c['id']}", "fetch_rules", {"contest_id": c["id"]}) for c in todo], "", "tool_use"

        checks = by_tool.get("check_deadline", [])
        pending = [c for c in contests if not [m for m in checks if m["arguments"]["deadline"] == c["deadline"]]]
        if pending:
            return [ToolCall(f"d{c['id']}", "check_deadline", {"deadline": c["deadline"]}) for c in pending], "", "tool_use"
        # one identical retry per failed check, the way models usually react to a tool error
        retry = []
        for c in contests:
            mine = [m for m in checks if m["arguments"]["deadline"] == c["deadline"]]
            if all(m["is_error"] for m in mine) and len(mine) < 2:
                retry.append(ToolCall(f"r{c['id']}", "check_deadline", {"deadline": c["deadline"]}))
        if retry:
            return retry, "", "tool_use"
        return [], self._final(contests, by_tool), "end_turn"

    def _final(self, contests: list[dict], by_tool: dict[str, list[dict]]) -> str:
        lines = []
        for c in contests:
            rules = next((m["content"] for m in by_tool["fetch_rules"] if m["arguments"]["contest_id"] == c["id"]), "")
            keys = dict(re.findall(r"KEY (\w+): (.*)", rules))
            ok = "KR ok" in keys.get("eligibility", "")
            ip = keys.get("ip", "unknown")
            good = [m for m in by_tool["check_deadline"]
                    if m["arguments"]["deadline"] == c["deadline"] and not m["is_error"]]
            days = json.loads(good[0]["content"])["days_left"] if good else None
            left = f"{days} days left" if days is not None else "days left: unknown (deadline tool failed)"
            lines.append(f"{c['name']}: {'eligible' if ok else 'NOT eligible'}; IP: {ip}; {left}")
        return "\n".join(lines)


DEEPSEEK_BASE_URL = "https://api.deepseek.com/anthropic"


class AnthropicModel:
    """Real model through the Anthropic SDK (or an Anthropic-compatible endpoint such as DeepSeek)."""

    provider = "anthropic"

    def __init__(self, model: str = "claude-sonnet-5-5", client: Any = None, max_tokens: int = 1024,
                 provider: str = "anthropic", api_key: str | None = None, base_url: str | None = None) -> None:
        if client is None:
            import anthropic

            kwargs: dict[str, Any] = {}
            if api_key:
                kwargs["api_key"] = api_key
            if base_url:
                kwargs["base_url"] = base_url
            client = anthropic.Anthropic(**kwargs)
        self.client, self.name, self.max_tokens = client, model, max_tokens
        self.provider = provider

    def respond(self, system: str, messages: list[dict], tools: list[dict]) -> ModelReply:
        resp = self.client.messages.create(model=self.name, max_tokens=self.max_tokens, system=system,
                                           tools=tools, messages=self._convert(messages))
        text = "".join(b.text for b in resp.content if b.type == "text")
        calls = [ToolCall(b.id, b.name, dict(b.input)) for b in resp.content if b.type == "tool_use"]
        out_msg = {"role": "assistant", "parts": (
            [{"type": "text", "content": text}] if text else []) + [
            {"type": "tool_call", "id": c.id, "name": c.name, "arguments": c.arguments} for c in calls]}
        return ModelReply(text, calls, resp.usage.input_tokens, resp.usage.output_tokens,
                          getattr(resp, "model", self.name), resp.stop_reason or "unknown", out_msg)

    @staticmethod
    def _convert(messages: list[dict]) -> list[dict]:
        out: list[dict] = []
        for m in messages:
            if m["role"] == "user":
                out.append({"role": "user", "content": m["content"]})
            elif m["role"] == "assistant":
                blocks = ([{"type": "text", "text": m["content"]}] if m.get("content") else []) + [
                    {"type": "tool_use", "id": c["id"], "name": c["name"], "input": c["arguments"]}
                    for c in m.get("tool_calls", [])]
                out.append({"role": "assistant", "content": blocks})
            else:  # tool result
                block = {"type": "tool_result", "tool_use_id": m["call_id"], "content": m["content"]}
                if m["is_error"]:
                    block["is_error"] = True
                if out and out[-1]["role"] == "user" and isinstance(out[-1]["content"], list):
                    out[-1]["content"].append(block)
                else:
                    out.append({"role": "user", "content": [block]})
        return out
