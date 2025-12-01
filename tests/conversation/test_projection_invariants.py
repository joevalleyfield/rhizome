from pathlib import Path
import json

import pytest

from rhizome.event_log import replay_events
from rhizome.graph import BackboneGraph, reduce_events

FIXTURE_DIR = Path("tests/data/conversation")

INVALID_REDUCE_FIXTURES = [
    ("missing_projection_order", "projection_order must be an integer"),
    ("noninteger_projection_order", "projection_order must be an integer"),
    ("skipped_projection_order", "non-sequential projection_order"),
    ("projection_type_mutation", "projection_type mutated"),
    ("missing_payload_role", "payload must include role string"),
    ("missing_payload_content", "payload must include content string"),
    ("duplicate_projection_id", "node already exists"),
]


def _load_events(name: str) -> list:
    path = FIXTURE_DIR / f"invalid_{name}.jsonl"
    return list(replay_events(path))


def test_replay_events_rejects_malformed_json() -> None:
    path = FIXTURE_DIR / "invalid_malformed.jsonl"
    with pytest.raises(json.JSONDecodeError):
        list(replay_events(path))


@pytest.mark.parametrize("name,expected", INVALID_REDUCE_FIXTURES)
def test_reduce_events_rejects_invalid_conversation(name: str, expected: str) -> None:
    events = _load_events(name)
    with pytest.raises(ValueError) as excinfo:
        reduce_events(BackboneGraph(), events)
    assert expected in str(excinfo.value)
