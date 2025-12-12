import json
from pathlib import Path

import pytest

from rhizome.event_log import EventLogEntry
from rhizome.graph import BackboneGraph, apply_event


def _load_jsonl(path: Path):
    events = []
    for line in path.read_text(encoding="utf-8").splitlines():
        data = json.loads(line)
        events.append(
            EventLogEntry(
                id=data["id"],
                ts=data["ts"],
                type=data["type"],
                actor=data.get("actor"),
                context=data.get("context"),
                metadata=data.get("metadata"),
                prev=data.get("prev"),
                hash=data.get("hash", ""),
                payload=data.get("payload", {}),
                source_path=None,
                line_number=None,
            )
        )
    return events


def test_chunk_log_replay_rejects_invalid_overlap():
    graph = BackboneGraph()
    events = _load_jsonl(Path("tests/data/events/chunk_overlap_invalid.jsonl"))

    apply_event(graph, events[0])
    with pytest.raises(ValueError):
        apply_event(graph, events[1])
