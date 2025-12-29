from __future__ import annotations

import json
from pathlib import Path

from rhizome.event_log import replay_events
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.porcelain.cli import main as porcelain_main


def test_projection_uuid_round_trip(tmp_path: Path) -> None:
    # Reuse simple.md fixture so bundle_id and anchors are deterministic.
    md_path = Path("tests/data/markdown/simple.md")

    log_path = tmp_path / "events.jsonl"
    nodes_dir = tmp_path / "nodes"
    proposal_path = tmp_path / "proposal.json"
    bundle_yaml = tmp_path / "bundle.yaml"
    export_path = tmp_path / "exported.md"

    # Build proposal from markdown and write it for reuse.
    from rhizome.markdown import parse_markdown_bundle

    proposal = parse_markdown_bundle(md_path)
    proposal_payload = {"bundle": proposal.bundle.__dict__, "nodes": proposal.nodes, "edges": proposal.edges}
    proposal_path.write_text(json.dumps(proposal_payload), encoding="utf-8")

    # Phase 1: accept markdown bundle using saved proposal
    rc = porcelain_main(
        [
            "bundle",
            "accept",
            "--proposal",
            str(proposal_path),
            "--apply",
            "--log",
            str(log_path),
            "--nodes-dir",
            str(nodes_dir),
        ]
    )
    assert rc == 0

    # Capture projection UUIDs from graph state
    graph = reduce_events(BackboneGraph(), replay_events(log_path))
    anchors = {nid: getattr(node.meta, "projection_hints", {}) for nid, node in graph.nodes.items()}

    # Phase 2: export bundle using the recorded bundle proposal (nodes already have projection uuids)
    bundle_yaml.write_text(
        "\n".join(
            [
                f"id: {proposal_payload['bundle']['id']}",
                f"name: {proposal_payload['bundle']['name']}",
                "nodes:",
                *[f"  - {n}" for n in proposal_payload["bundle"]["nodes"]],
                "edges:",
                *[f"  - {e}" for e in proposal_payload["bundle"]["edges"]],
                "events: []",
            ]
        ),
        encoding="utf-8",
    )

    rc = porcelain_main(
        [
            "bundle",
            "export",
            "--bundle",
            str(bundle_yaml),
            "--nodes-dir",
            str(nodes_dir),
            "--log",
            str(log_path),
            "--out",
            str(export_path),
        ]
    )
    assert rc == 0

    # Phase 3: re-accept exported markdown and ensure projection UUIDs are preserved
    log2 = tmp_path / "events2.jsonl"
    nodes2 = tmp_path / "nodes2"
    rc = porcelain_main(
        [
            "bundle",
            "accept",
            "--from-md",
            str(export_path),
            "--apply",
            "--log",
            str(log2),
            "--nodes-dir",
            str(nodes2),
        ]
    )
    assert rc == 0

    re_graph = reduce_events(BackboneGraph(), replay_events(log2))
    for _node_id, hints in anchors.items():
        if not hints:
            continue
        anchor = hints.get("anchor")
        if not anchor:
            continue
        assert any(getattr(node.meta, "projection_hints", {}).get("anchor") == anchor for node in re_graph.nodes.values())
