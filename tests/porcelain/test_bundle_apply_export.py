from __future__ import annotations

import json
from pathlib import Path

import yaml

from rhizome.markdown import parse_markdown_bundle
from rhizome.porcelain.cli import main as porcelain_main
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.event_log import replay_events


def _dump_proposal(proposal, path: Path) -> None:
    path.write_text(
        json.dumps(
            {
                "bundle": {
                    "id": proposal.bundle.id,
                    "name": proposal.bundle.name,
                    "nodes": proposal.bundle.nodes,
                    "edges": proposal.bundle.edges,
                    "events": proposal.bundle.events,
                    "metadata": proposal.bundle.metadata,
                },
                "nodes": proposal.nodes,
                "edges": proposal.edges,
                "outline": proposal.outline,
                "toc": proposal.toc,
                "slug_map": proposal.slug_map,
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


def test_bundle_apply_and_export_round_trip(tmp_path: Path) -> None:
    md_path = Path("tests/data/markdown/simple.md")
    proposal = parse_markdown_bundle(md_path)

    proposal_path = tmp_path / "proposal.json"
    _dump_proposal(proposal, proposal_path)

    nodes_dir = tmp_path / "nodes"
    log_path = tmp_path / "events.jsonl"

    # Apply proposal via porcelain CLI.
    apply_rc = porcelain_main(
        [
            "bundle",
            "accept",
            "--apply",
            "--proposal",
            str(proposal_path),
            "--nodes-dir",
            str(nodes_dir),
            "--log",
            str(log_path),
        ]
    )
    assert apply_rc == 0

    created_node_ids = {
        event.payload["node"]["id"]  # type: ignore[index]
        for event in replay_events(log_path)
        if event.type == "node_created"
    }
    assert created_node_ids == {node["id"] for node in proposal.nodes}

    graph = reduce_events(BackboneGraph(), replay_events(log_path))
    # Document root is tagged with "document".
    root_id = next(node_id for node_id, node in graph.nodes.items() if "document" in node.meta.tags)
    anchor_by_id = {
        node_id: getattr(node.meta, "projection_hints", {}).get("anchor")
        for node_id, node in graph.nodes.items()
    }

    section_edges = [e for e in graph.edges.values() if e.role == "section" and e.from_id == root_id]
    section_targets = {e.to_id for e in section_edges}
    # H1 under document (resolve by anchor slug)
    assert any(anchor_by_id.get(tgt) == "title" for tgt in section_targets)

    next_edges = {e.from_id: e.to_id for e in graph.edges.values() if e.role == "next"}
    # Expect Section A -> Section B order.
    section_a_id = next(nid for nid, anchor in anchor_by_id.items() if anchor == "section-a")
    section_b_id = next(nid for nid, anchor in anchor_by_id.items() if anchor == "section-b")
    assert next_edges[section_a_id] == section_b_id

    # Prepare bundle YAML for export command.
    bundle_yaml = tmp_path / "bundle.yaml"
    bundle_yaml.write_text(yaml.safe_dump(proposal.bundle.__dict__), encoding="utf-8")
    export_path = tmp_path / "exported.md"

    export_rc = porcelain_main(
        [
            "bundle",
            "export",
            "--bundle",
            str(bundle_yaml),
            "--out",
            str(export_path),
            "--nodes-dir",
            str(nodes_dir),
            "--log",
            str(log_path),
        ]
    )
    assert export_rc == 0

    output = export_path.read_text(encoding="utf-8")
    assert "# Title" in output
    assert "## Section A" in output
    assert "## Section B" in output
    # Preserve ordering of sections.
    assert output.index("## Section A") < output.index("## Section B")
    assert "Content A" in output
    assert "Content B" in output
