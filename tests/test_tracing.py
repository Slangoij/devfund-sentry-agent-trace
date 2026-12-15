import json

from conftest import attr
from scout_trace.agent import run_agent
from scout_trace.demo import TASK
from scout_trace.models import SimModel


def by_op(spans, op):
    return [s for s in spans if attr(s, "sentry.op") == op]


def test_span_hierarchy_and_counts(capture):
    r = run_agent(TASK, SimModel(), "fixed")
    spans = capture.spans()
    roots = by_op(spans, "gen_ai.invoke_agent")
    chats, tools_ = by_op(spans, "gen_ai.chat"), by_op(spans, "gen_ai.execute_tool")
    assert len(roots) == 1 and roots[0]["is_segment"] is True
    assert len(chats) == r.steps and len(tools_) == r.tool_calls
    root_id = roots[0]["span_id"]
    assert all(s["parent_span_id"] == root_id for s in chats + tools_)
    assert roots[0]["name"] == "invoke_agent contest-scout"
    assert {s["name"] for s in chats} == {"chat offline-sim-1"}


def test_chat_spans_carry_token_usage_that_sums_to_the_run(capture):
    r = run_agent(TASK, SimModel(), "naive")
    chats = by_op(capture.spans(), "gen_ai.chat")
    assert all(isinstance(attr(s, "gen_ai.usage.input_tokens"), int) for s in chats)
    assert sum(attr(s, "gen_ai.usage.input_tokens") for s in chats) == r.input_tokens
    assert sum(attr(s, "gen_ai.usage.output_tokens") for s in chats) == r.output_tokens
    root = by_op(capture.spans(), "gen_ai.invoke_agent")[0]
    assert attr(root, "gen_ai.usage.total_tokens") == r.total_tokens
    assert attr(root, "app.tool_errors") == 4


def test_failed_tool_calls_are_marked_as_errors_with_type(capture):
    run_agent(TASK, SimModel(), "naive")
    failed = [s for s in by_op(capture.spans(), "gen_ai.execute_tool") if s["status"] == "error"]
    assert len(failed) == 4
    assert all(attr(s, "gen_ai.tool.name") == "check_deadline" for s in failed)
    assert all(attr(s, "error.type") == "ValueError" for s in failed)


def test_fixed_run_has_no_error_spans(capture):
    run_agent(TASK, SimModel(), "fixed")
    spans = by_op(capture.spans(), "gen_ai.execute_tool")
    assert spans and all(s["status"] == "ok" for s in spans)


def test_conversation_id_is_shared_by_every_ai_span(capture):
    run_agent(TASK, SimModel(), "fixed", conversation_id="conv-test-1")
    ai_spans = [s for s in capture.spans() if str(attr(s, "sentry.op")).startswith("gen_ai.")]
    ids = {attr(s, "gen_ai.conversation.id") for s in ai_spans}
    assert ids == {"conv-test-1"}


def test_messages_use_the_documented_json_shape(capture):
    run_agent(TASK, SimModel(), "fixed")
    root = by_op(capture.spans(), "gen_ai.invoke_agent")[0]
    msgs = json.loads(attr(root, "gen_ai.input.messages"))
    assert msgs[0]["role"] == "user" and msgs[0]["parts"][0]["type"] == "text"
    chat = by_op(capture.spans(), "gen_ai.chat")[0]
    out = json.loads(attr(chat, "gen_ai.output.messages"))
    assert out[0]["parts"][0]["type"] == "tool_call"
    assert json.loads(attr(chat, "gen_ai.response.finish_reasons")) == ["tool_use"]


def test_consecutive_runs_get_distinct_trace_ids(capture):
    r1 = run_agent(TASK, SimModel(), "naive", conversation_id="conv-a")
    r2 = run_agent(TASK, SimModel(), "fixed", conversation_id="conv-b")
    assert r1.trace_id and r2.trace_id and r1.trace_id != r2.trace_id


def test_auto_enabling_integrations_disabled(capture):
    import sentry_sdk

    enabled = set(sentry_sdk.get_client().integrations.keys())
    assert "anthropic" not in enabled
    assert "httpx2" not in enabled
