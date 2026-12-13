import pytest

from scout_trace import tracing


@pytest.fixture
def capture():
    cap = tracing.CapturingTransport()
    tracing.init_tracing(capture=cap)
    return cap


def attr(span: dict, key: str):
    entry = span["attributes"].get(key)
    return None if entry is None else entry["value"]
