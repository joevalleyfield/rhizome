from __future__ import annotations

from pathlib import Path

from rhizome.bundle_acceptance import plan_bundle_acceptance, proposal_from_dict
from rhizome.graph import BackboneGraph
from rhizome.markdown import parse_markdown_bundle


def test_projection_metadata_passthrough_in_edges() -> None:
    md_path = Path("tests/data/markdown/simple.md")
    proposal = parse_markdown_bundle(md_path)
    proposal_dict = {"bundle": proposal.bundle.__dict__, "nodes": proposal.nodes, "edges": proposal.edges}
    parsed = proposal_from_dict(proposal_dict)

    result = plan_bundle_acceptance(parsed, BackboneGraph(), actor="test", context="test")
    assert result.valid

    edge_events = [evt for evt in result.events if evt["type"] == "edge_created"]  # type: ignore[index]
    assert edge_events, "expected edge_created events"
    payloads = [evt["payload"]["edge"] for evt in edge_events]  # type: ignore[index]

    assert any("projection" in edge for edge in payloads), "projection metadata should be included in emitted edges"
