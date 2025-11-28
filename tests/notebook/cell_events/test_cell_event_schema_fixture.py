import json
from pathlib import Path

import yaml

from rhizome.event_log import EventLogEntry
from rhizome.graph import BackboneGraph, reduce_events


def test_cell_event_fixture_round_trip(tmp_path: Path) -> None:
    """Load schema example fixture and ensure reducer accepts it."""

    # Build a fixture from the schema example
    fixture = {
        "id": "96e79c32-7f65-4d8c-8133-8aa3146305f8",
        "ts": "2025-01-01T00:00:02Z",
        "type": "cell_executed",
        "actor": "notebook_bridge",
        "context": "nb-1",
        "prev": None,
        "hash": "",
        "payload": {
            "cell": {
                "id": "cell:nb-1/c1",
                "notebook_id": "nb-1",
                "cell_id": "c1",
                "cell_type": "code",
                "language": "python",
                "source": "x = 1",
                "metadata": {"order": {"position": 0}, "tags": ["notebook:nb-1"], "execution_count": 1},
                "outputs": [{"type": "stream", "text": "hello\n"}],
            }
        },
    }

    fixture_path = tmp_path / "cell_event.yaml"
    fixture_path.write_text(json.dumps(fixture), encoding="utf-8")

    # Reducer should accept creation + execution and produce a node with execution outputs.
    created = EventLogEntry.from_dict(
        {
            **fixture,
            "type": "cell_created",
            "payload": {k: v for k, v in fixture["payload"].items()},
        }
    )
    executed = EventLogEntry.from_dict(fixture)
    graph = reduce_events(BackboneGraph(), [created, executed])
    node = graph.nodes["cell:nb-1/c1"]
    assert node.meta.order == {"position": 0}
    assert "notebook:nb-1" in node.meta.tags
    assert "execution" in node.body.content
