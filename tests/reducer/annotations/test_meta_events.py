from rhizome.event_log import EventLogEntry
from rhizome.graph import BackboneGraph, apply_event
from rhizome.nodes import BodySection, MetaSection, Node, SemanticSection


def _event(event_id: str, etype: str, payload: dict) -> EventLogEntry:
    return EventLogEntry.from_dict(
        {
            "id": event_id,
            "ts": "2025-01-01T00:00:00Z",
            "type": etype,
            "actor": "tester",
            "context": None,
            "prev": None,
            "hash": "",
            "payload": payload,
        }
    )


def test_meta_attached_preserves_projection_hints():
    graph = BackboneGraph()
    node = Node(
        type="annotation",
        id="n1",
        name=None,
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="markdown", content="hi"),
        meta=MetaSection(tags=["t"], projection_hints={"slug": "n1"}),
    )
    graph.add_node(node)

    evt = _event(
        "e1",
        "meta_attached",
        {"target_type": "node", "target_id": "n1", "meta": {"projection_hints": {"uuid": "u1"}}},
    )
    apply_event(graph, evt)

    updated = graph.nodes["n1"]
    assert updated.meta.projection_hints["slug"] == "n1"
    assert updated.meta.projection_hints["uuid"] == "u1"


def test_meta_detached_is_noop():
    graph = BackboneGraph()
    node = Node(
        type="annotation",
        id="n1",
        name=None,
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="markdown", content="hi"),
        meta=MetaSection(tags=["t"], projection_hints={"slug": "n1"}),
    )
    graph.add_node(node)

    evt = _event("e2", "meta_detached", {"target_type": "node", "target_id": "n1", "keys": ["projection_hints"]})
    apply_event(graph, evt)
    assert graph.nodes["n1"].meta.projection_hints["slug"] == "n1"
