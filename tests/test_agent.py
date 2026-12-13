import pytest

from scout_trace.agent import run_agent
from scout_trace.demo import TASK
from scout_trace.models import SimModel


def test_naive_run_has_tool_errors_and_unknown_deadlines(capture):
    r = run_agent(TASK, SimModel(), "naive")
    assert r.tool_errors == 4          # two non-ISO deadlines, each retried once
    assert r.unknown_deadlines == 2
    assert "unknown" in r.answer


def test_fixed_run_has_no_errors_and_complete_answer(capture):
    r = run_agent(TASK, SimModel(), "fixed")
    assert r.tool_errors == 0
    assert r.unknown_deadlines == 0
    assert r.answer.count("days left") == 4
    assert "NOT eligible" in r.answer          # the US-only contest
    assert "assign intellectual property" in r.answer


def test_fix_cuts_tokens_by_more_than_half_and_calls_by_less(capture):
    n = run_agent(TASK, SimModel(), "naive")
    f = run_agent(TASK, SimModel(), "fixed")
    assert f.total_tokens < n.total_tokens * 0.5
    assert f.tool_calls < n.tool_calls
    assert f.cost_usd_est < n.cost_usd_est


def test_input_tokens_grow_with_history_in_naive_run(capture):
    n = run_agent(TASK, SimModel(), "naive")
    assert n.step_input_tokens == sorted(n.step_input_tokens)
    assert n.step_input_tokens[-1] > 4 * n.step_input_tokens[0]


def test_bad_variant_rejected(capture):
    with pytest.raises(ValueError):
        run_agent(TASK, SimModel(), "other")
