from copy import deepcopy
from pathlib import Path

import pytest

from rhizome.event_log import EventLogEntry
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.notebook.bridge import session_to_events
from rhizome.tools.notebook_bridge import _load_session


def _loaded_session(path: str) -> object:
    return _load_session(Path(path), None)


def _event_for_anchor(events: list[dict], anchor: str) -> dict:
    for event in events:
        node = event["payload"].get("node") if event["type"].startswith("node_") else None
        if isinstance(node, dict) and node.get("meta", {}).get("projection_hints", {}).get("anchor") == anchor:
            return event
    raise AssertionError(f"no event found for anchor {anchor}")


def test_notebook_projection_conflict_raises() -> None:
    session = _loaded_session("tests/data/notebook/roundtrip.json")
    events = session_to_events(session)
    base_event = _event_for_anchor(events, "md1")
    base_event["payload"]["node"]["meta"]["projection_hints"]["uuid"] = "conflict-uuid"

    conflict_event = deepcopy(base_event)
    conflict_event["id"] = "conflict-md1"
    conflict_event["payload"]["node"]["id"] = "md1-conflict"
    conflict_event["payload"]["node"]["meta"]["projection_hints"]["uuid"] = "canonical-uuid"

    entries = [EventLogEntry.from_dict(event) for event in events + [conflict_event]]

    with pytest.raises(ValueError, match="projection identity conflict"):
        reduce_events(BackboneGraph(), entries)
