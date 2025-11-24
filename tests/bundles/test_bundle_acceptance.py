from pathlib import Path

from rhizome.bundle_acceptance import plan_bundle_acceptance
from rhizome.bundles import Bundle
from rhizome.event_log import EventLogEntry, replay_events
from rhizome.graph import BackboneGraph, apply_event, reduce_events
from rhizome.markdown import BundleProposal


def _canonical_graph() -> BackboneGraph:
    return reduce_events(BackboneGraph(), replay_events(Path("tests/data/events/simple_flow.jsonl")))


def test_valid_acceptance_emits_events_and_updates_graph() -> None:
    canonical = _canonical_graph()
    bundle = Bundle(
        id="bundle-accept-demo",
        name="Acceptance Demo",
        nodes=["note-1"],
        edges=["note-edge"],
        events=[],
        metadata={},
    )
    proposal = BundleProposal(
        bundle=bundle,
        nodes=[
            {
                "type": "annotation",
                "id": "note-1",
                "name": "Note 1",
                "semantic": {"inputs": [], "outputs": [], "edges": []},
                "body": {"format": "markdown", "content": "note content"},
                "meta": {"tags": ["heading"]},
            }
        ],
        edges=[
            {
                "id": "note-edge",
                "type": "annotation",
                "from": "flow-story-1",
                "to": "note-1",
                "role": "section",
            }
        ],
        outline="",
        toc="",
        slug_map={},
    )

    result = plan_bundle_acceptance(
        proposal,
        canonical,
        actor="tester",
        context="demo",
        timestamp="2025-01-02T00:00:00Z",
    )
    assert result.valid
    assert result.messages == []
    assert [e["type"] for e in result.events] == ["node_created", "edge_created"]

    for event_dict in result.events:
        entry = EventLogEntry.from_dict(event_dict)
        apply_event(canonical, entry)

    assert "note-1" in canonical.nodes
    assert any(edge.to_id == "note-1" for edge in canonical.edges.values())


def test_semantic_cycle_is_rejected() -> None:
    canonical = _canonical_graph()
    bundle = Bundle(
        id="bundle-cycle",
        name="Cycle Bundle",
        nodes=[],
        edges=["cycle-edge"],
        events=[],
        metadata={},
    )
    proposal = BundleProposal(
        bundle=bundle,
        nodes=[],
        edges=[
            {
                "id": "cycle-edge",
                "type": "semantic",
                "from": "flow-story-1",
                "to": "flow-seq-1",
            }
        ],
        outline="",
        toc="",
        slug_map={},
    )

    result = plan_bundle_acceptance(proposal, canonical, timestamp="2025-01-02T00:00:00Z")
    assert not result.valid
    assert result.events == []
    assert any("cycle" in msg.text for msg in result.messages)
