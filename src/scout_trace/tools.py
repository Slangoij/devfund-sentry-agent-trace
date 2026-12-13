"""Agent tools. `variant` selects the behaviour seen in the traces:

naive  - returns whole rule documents and only understands ISO dates (the flawed version)
fixed  - returns only the key clauses and understands the date formats found in real rules
"""
from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path
from typing import Any, Callable

DATA = Path(__file__).resolve().parents[2] / "data"
TODAY = dt.date(2026, 12, 13)

TOOL_DEFS = [
    {"name": "search_contests", "description": "List contests matching a query.",
     "input_schema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
    {"name": "fetch_rules", "description": "Fetch the official rules of one contest.",
     "input_schema": {"type": "object", "properties": {"contest_id": {"type": "string"}}, "required": ["contest_id"]}},
    {"name": "check_deadline", "description": "Days left until a deadline string, counted from today.",
     "input_schema": {"type": "object", "properties": {"deadline": {"type": "string"}}, "required": ["deadline"]}},
]

_DATE_FORMATS = ("%Y-%m-%d", "%m/%d/%Y %I:%M %p", "%b %d, %Y")


def search_contests(query: str, variant: str = "fixed") -> list[dict]:
    return json.loads((DATA / "contests.json").read_text())


def fetch_rules(contest_id: str, variant: str = "fixed") -> str:
    path = DATA / "rules" / f"{contest_id}.txt"
    if not re.fullmatch(r"c\d+", contest_id) or not path.exists():
        raise FileNotFoundError(f"unknown contest id: {contest_id!r}")
    text = path.read_text()
    if variant == "naive":
        return text
    keys = [ln for ln in text.splitlines() if ln.startswith("KEY ")]
    return "\n".join(keys)


def parse_deadline(deadline: str, variant: str = "fixed") -> dt.date:
    if variant == "naive":
        return dt.datetime.strptime(deadline, "%Y-%m-%d").date()
    cleaned = re.sub(r"\s+[A-Z]{2,4}$", "", deadline.strip())  # drop a trailing time zone such as PST
    for fmt in _DATE_FORMATS:
        try:
            return dt.datetime.strptime(cleaned, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"unrecognised deadline {deadline!r}; supported: {', '.join(_DATE_FORMATS)}")


def check_deadline(deadline: str, variant: str = "fixed") -> dict:
    day = parse_deadline(deadline, variant)
    return {"deadline_iso": day.isoformat(), "days_left": (day - TODAY).days}


REGISTRY: dict[str, Callable[..., Any]] = {
    "search_contests": search_contests,
    "fetch_rules": fetch_rules,
    "check_deadline": check_deadline,
}


def run_tool(name: str, arguments: dict, variant: str) -> Any:
    if name not in REGISTRY:
        raise KeyError(f"unknown tool: {name}")
    return REGISTRY[name](variant=variant, **arguments)
