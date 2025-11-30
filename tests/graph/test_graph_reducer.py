from pathlib import Path
from typing import List

import pytest

from rhizome.event_log import EventLogEntry
from rhizome.graph import BackboneGraph, GraphEdge, apply_event, reduce_events
from rhizome.nodes import load_node


def _event_from_payload(event_id: str, etype: str, payload: dict) -> EventLogEntry:
    return EventLogEntry(
        id=event_id,
        ts="2025-11-17T17:24:00Z",
        type=etype,
        actor="test",
        context="session:test",
        prev=None,
        hash="",  # hash is irrelevant for reducer tests
        payload=payload,
    )


def test_node_lifecycle_via_events(tmp_path: Path) -> None:
    # Load a real node from disk and use its structure in an event payload.
    node_path = Path("examples/simple_flow/compute_velocity.yaml")
    node = load_node(node_path)

    node_payload = {
        "node": {
            "type": node.type,
            "id": node.id,
            "name": node.name,
            "semantic": {
                "inputs": [vars(p) for p in node.semantic.inputs],
                "outputs": [vars(p) for p in node.semantic.outputs],
                "edges": [],
            },
            "body": {"format": node.body.format, "content": node.body.content},
            "meta": {
                "tags": node.meta.tags,
                "created": node.meta.created,
                "modified": node.meta.modified,
            },
        }
    }

    created = _event_from_payload("e1", "node_created", node_payload)
    updated_payload = node_payload.copy()
    updated_payload["node"] = dict(updated_payload["node"], name="compute_velocity_v2")
    updated = _event_from_payload(
        "e2",
        "node_updated",
        {"prior_id": node.id, **updated_payload},
    )
    deleted = _event_from_payload("e3", "node_deleted", {"id": node.id})

    graph = BackboneGraph()
    reduce_events(graph, [created, updated, deleted])

    assert node.id not in graph.nodes


def test_semantic_edge_cycle_detection() -> None:
    # Build a tiny graph with two nodes and one semantic edge, then attempt to
    # add a reverse edge which should violate the DAG constraint.
    node_a_payload = {
        "node": {
            "type": "definition",
            "id": "node-a",
            "name": "A",
            "semantic": {"inputs": [], "outputs": [], "edges": []},
            "body": {"format": "markdown", "content": "A"},
            "meta": {"tags": [], "created": None, "modified": None},
        }
    }
    node_b_payload = {
        "node": {
            "type": "definition",
            "id": "node-b",
            "name": "B",
            "semantic": {"inputs": [], "outputs": [], "edges": []},
            "body": {"format": "markdown", "content": "B"},
            "meta": {"tags": [], "created": None, "modified": None},
        }
    }

    graph = BackboneGraph()
    reduce_events(
        graph,
        [
            _event_from_payload("n1", "node_created", node_a_payload),
            _event_from_payload("n2", "node_created", node_b_payload),
        ],
    )

    edge1 = _event_from_payload(
        "e1",
        "edge_created",
        {
            "edge": {
                "id": "edge-1",
                "type": "semantic",
                "from": "node-a",
                "to": "node-b",
            }
        },
    )
    apply_event(graph, edge1)

    edge2 = _event_from_payload(
        "e2",
        "edge_created",
        {
            "edge": {
                "id": "edge-2",
                "type": "semantic",
                "from": "node-b",
                "to": "node-a",
            }
        },
    )

    try:
        apply_event(graph, edge2)
    except ValueError as exc:
        assert "cycle" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("expected semantic cycle detection to raise")


def test_apply_invalid_edge_missing_fields() -> None:
    graph = BackboneGraph()
    with pytest.raises(ValueError):
        apply_event(
            graph,
            EventLogEntry(
                id="e1",
                ts="2025-01-01T00:00:00Z",
                type="edge_created",
                actor=None,
                context=None,
                payload={"edge": {"id": "e1"}},
            ),
        )


def test_apply_edge_rejects_invalid_projection_metadata() -> None:
    graph = BackboneGraph()
    evt = EventLogEntry(
        id="e-proj",
        ts="2025-01-01T00:00:00Z",
        type="edge_created",
        actor=None,
        context=None,
        payload={
            "edge": {
                "id": "e1",
                "type": "semantic",
                "from": "a",
                "to": "b",
                "projection": {"unknown": "x"},
            }
        },
    )
    with pytest.raises(ValueError):
        apply_event(graph, evt)
