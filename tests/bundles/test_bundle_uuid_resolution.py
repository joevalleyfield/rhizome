from pathlib import Path

from rhizome.bundle_acceptance import plan_bundle_acceptance
from rhizome.bundles import Bundle
from rhizome.event_log import EventLogEntry
from rhizome.graph import BackboneGraph, apply_event
from rhizome.markdown import parse_markdown_bundle


def test_bundle_acceptance_accepts_projection_uuid_targets(tmp_path: Path) -> None:
    canonical = BackboneGraph()
    proposal = parse_markdown_bundle(Path("tests/data/markdown/simple.md"))

    # Simulate a consumer that references the heading by projection uuid
    heading = next(n for n in proposal.nodes if n["meta"]["projection_hints"]["anchor"] == "section-a")
    uuid = heading["meta"]["projection_hints"]["uuid"]

    # Rebuild bundle edges to use uuid instead of slug id
    edges = []
    for edge in proposal.edges:
        e = dict(edge)
        if e["to"] == heading["id"]:
            e["to"] = uuid
        if e["from"] == heading["id"]:
            e["from"] = uuid
        edges.append(e)

    bundle_nodes = [uuid if n == heading["id"] else n for n in proposal.bundle.nodes]
    bundle = Bundle(
        id=proposal.bundle.id,
        name=proposal.bundle.name,
        nodes=bundle_nodes,
        edges=[e["id"] for e in edges],
        events=[],
        metadata=proposal.bundle.metadata,
    )

    proposal_like = type("Proposal", (), {"bundle": bundle, "nodes": proposal.nodes, "edges": edges})

    result = plan_bundle_acceptance(proposal_like, canonical, timestamp="2025-01-03T00:00:00Z")
    assert result.valid

    for event_dict in result.events:
        apply_event(canonical, EventLogEntry.from_dict(event_dict))

    # Heading id should still be the slug id
    assert heading["id"] in canonical.nodes
