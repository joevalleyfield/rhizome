from rhizome.event_log import EventLogEntry
from rhizome.graph import BackboneGraph, reduce_events


def _evt(raw: dict) -> EventLogEntry:
    return EventLogEntry.from_dict(raw)


def test_annotation_events_apply_and_reorder() -> None:
    events = [
        _evt(
            {
                "id": "e-node-target",
                "ts": "2025-01-01T00:00:00Z",
                "type": "node_created",
                "payload": {
                    "node": {
                        "type": "definition",
                        "id": "target",
                        "name": "Target",
                        "semantic": {"inputs": [], "outputs": [], "edges": []},
                        "body": {"format": "markdown", "content": "target"},
                        "meta": {"tags": []},
                    }
                },
            }
        ),
        _evt(
            {
                "id": "e-annotation-create",
                "ts": "2025-01-01T00:00:01Z",
                "type": "annotation_created",
                "payload": {
                    "annotation": {
                        "type": "annotation",
                        "id": "note-1",
                        "name": "Note",
                        "semantic": {
                            "inputs": [],
                            "outputs": [],
                            "edges": [{"kind": "annotation", "to": "target", "role": "comment"}],
                        },
                        "body": {"format": "markdown", "content": "hello"},
                        "meta": {"tags": ["annotation"], "order": {"position": 2}},
                    }
                },
            }
        ),
        _evt(
            {
                "id": "e-annotation-edge",
                "ts": "2025-01-01T00:00:02Z",
                "type": "edge_created",
                "payload": {
                    "edge": {
                        "id": "edge-annotation",
                        "type": "annotation",
                        "from": "note-1",
                        "to": "target",
                        "role": "comment",
                    }
                },
            }
        ),
        _evt(
            {
                "id": "e-annotation-reorder",
                "ts": "2025-01-01T00:00:03Z",
                "type": "annotation_reordered",
                "payload": {"id": "note-1", "order": {"position": 1, "key": "target#0"}},
            }
        ),
    ]

    graph = reduce_events(BackboneGraph(), events)

    note = graph.nodes["note-1"]
    assert note.meta.order == {"position": 1, "key": "target#0"}
    assert "edge-annotation" in graph.edges
    assert graph.edges["edge-annotation"].type == "annotation"


def test_annotation_deleted_removes_incident_edges() -> None:
    events = [
        _evt(
            {
                "id": "e-node-target",
                "ts": "2025-01-01T00:00:00Z",
                "type": "node_created",
                "payload": {
                    "node": {
                        "type": "definition",
                        "id": "target",
                        "name": "Target",
                        "semantic": {"inputs": [], "outputs": [], "edges": []},
                        "body": {"format": "markdown", "content": "target"},
                        "meta": {"tags": []},
                    }
                },
            }
        ),
        _evt(
            {
                "id": "e-annotation-create",
                "ts": "2025-01-01T00:00:01Z",
                "type": "annotation_created",
                "payload": {
                    "annotation": {
                        "type": "annotation",
                        "id": "note-1",
                        "semantic": {"inputs": [], "outputs": [], "edges": []},
                        "body": {"format": "markdown", "content": "hello"},
                        "meta": {"tags": ["annotation"]},
                    }
                },
            }
        ),
        _evt(
            {
                "id": "e-annotation-edge",
                "ts": "2025-01-01T00:00:02Z",
                "type": "edge_created",
                "payload": {
                    "edge": {
                        "id": "edge-annotation",
                        "type": "annotation",
                        "from": "note-1",
                        "to": "target",
                        "role": "comment",
                    }
                },
            }
        ),
        _evt(
            {
                "id": "e-annotation-delete",
                "ts": "2025-01-01T00:00:03Z",
                "type": "annotation_deleted",
                "payload": {"id": "note-1"},
            }
        ),
    ]

    graph = reduce_events(BackboneGraph(), events)

    assert "note-1" not in graph.nodes
    assert "edge-annotation" not in graph.edges
