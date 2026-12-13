import datetime as dt

import pytest

from scout_trace import tools


@pytest.mark.parametrize("text,expected", [
    ("12/27/2026 11:59 PM PST", dt.date(2026, 12, 27)),
    ("2026-12-21", dt.date(2026, 12, 21)),
    ("Jan 4, 2027", dt.date(2027, 1, 4)),
])
def test_fixed_parser_accepts_real_world_formats(text, expected):
    assert tools.parse_deadline(text, "fixed") == expected


def test_naive_parser_only_knows_iso():
    assert tools.parse_deadline("2026-12-21", "naive") == dt.date(2026, 12, 21)
    with pytest.raises(ValueError):
        tools.parse_deadline("Jan 4, 2027", "naive")


def test_fixed_parser_error_lists_supported_formats():
    with pytest.raises(ValueError, match="supported"):
        tools.parse_deadline("next friday", "fixed")


def test_days_left_counts_from_fixed_today():
    assert tools.check_deadline("2026-12-21", "fixed")["days_left"] == 8


def test_fixed_rules_keep_only_key_clauses_and_are_much_smaller():
    full = tools.fetch_rules("c1", "naive")
    short = tools.fetch_rules("c1", "fixed")
    assert all(line.startswith("KEY ") for line in short.splitlines())
    assert len(short) * 8 < len(full)
    assert "KEY ip:" in short and "KEY eligibility:" in short


def test_fetch_rules_rejects_path_tricks():
    with pytest.raises(FileNotFoundError):
        tools.fetch_rules("../contests", "fixed")
    with pytest.raises(FileNotFoundError):
        tools.fetch_rules("c99", "fixed")


def test_unknown_tool_name_is_an_error():
    with pytest.raises(KeyError):
        tools.run_tool("rm_rf", {}, "fixed")
