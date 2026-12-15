from types import SimpleNamespace as NS

from conftest import attr
from scout_trace.agent import run_agent
from scout_trace.models import AnthropicModel


class StubClient:
    """Mimics anthropic.Anthropic().messages.create with a scripted two-turn exchange."""

    def __init__(self):
        self.calls = []
        self.messages = self

    def create(self, **kw):
        self.calls.append(kw)
        if len(self.calls) == 1:
            content = [NS(type="text", text="Let me look."),
                       NS(type="tool_use", id="tu_1", name="search_contests", input={"query": "q"})]
            return NS(content=content, usage=NS(input_tokens=120, output_tokens=30),
                      stop_reason="tool_use", model="claude-stub-1")
        return NS(content=[NS(type="text", text="done")], usage=NS(input_tokens=200, output_tokens=5),
                  stop_reason="end_turn", model="claude-stub-1")


def test_adapter_round_trip_and_token_attributes(capture):
    stub = StubClient()
    r = run_agent("task", AnthropicModel(client=stub), "fixed")
    assert r.answer == "done" and r.steps == 2 and r.tool_calls == 1
    assert (r.input_tokens, r.output_tokens) == (320, 35)
    second = stub.calls[1]["messages"]
    assert second[1]["role"] == "assistant" and second[1]["content"][1]["type"] == "tool_use"
    assert second[2]["role"] == "user" and second[2]["content"][0]["type"] == "tool_result"
    assert second[2]["content"][0]["tool_use_id"] == "tu_1"
    chats = [s for s in capture.spans() if attr(s, "sentry.op") == "gen_ai.chat"]
    assert [attr(s, "gen_ai.usage.input_tokens") for s in chats] == [120, 200]
    assert {attr(s, "gen_ai.provider.name") for s in chats} == {"anthropic"}
    assert {attr(s, "gen_ai.response.model") for s in chats} == {"claude-stub-1"}


def test_tool_error_is_sent_back_with_is_error_flag(capture):
    msgs = [{"role": "user", "content": "x"},
            {"role": "assistant", "content": "", "tool_calls": [{"id": "a", "name": "check_deadline", "arguments": {}}]},
            {"role": "tool", "tool": "check_deadline", "arguments": {}, "call_id": "a",
             "content": "ValueError: bad", "is_error": True}]
    out = AnthropicModel._convert(msgs)
    assert out[-1]["content"][0]["is_error"] is True


def test_custom_provider_and_model_name_are_recorded_on_spans(capture):
    stub = StubClient()
    r = run_agent("task", AnthropicModel(model="deepseek-chat", provider="deepseek", client=stub), "fixed")
    assert r.steps == 2 and r.trace_id
    chats = [s for s in capture.spans() if attr(s, "sentry.op") == "gen_ai.chat"]
    assert {attr(s, "gen_ai.provider.name") for s in chats} == {"deepseek"}
    assert {attr(s, "gen_ai.request.model") for s in chats} == {"deepseek-chat"}
