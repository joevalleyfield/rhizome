from __future__ import annotations

import json
from pathlib import Path

from rhizome.porcelain.cli import main as porcelain_main


def test_bundle_export_prefers_projection_uuid(tmp_path: Path) -> None:
    # Accept markdown bundle to produce nodes/events with projection UUIDs.
    md_path = Path("tests/data/markdown/simple.md")
    bundle_json = tmp_path / "proposal.json"
    log_path = tmp_path / "events.jsonl"
    nodes_dir = tmp_path / "nodes"
    bundle_yaml = tmp_path / "bundle.yaml"
    export_path = tmp_path / "exported.md"

    # Build markdown proposal
    from rhizome.markdown import parse_markdown_bundle

    proposal = parse_markdown_bundle(md_path)
    proposal_payload = {"bundle": proposal.bundle.__dict__, "nodes": proposal.nodes, "edges": proposal.edges}
    bundle_json.write_text(json.dumps(proposal_payload), encoding="utf-8")

    # Accept + apply
    rc = porcelain_main(
        [
            "bundle",
            "accept",
            "--proposal",
            str(bundle_json),
            "--apply",
            "--log",
            str(log_path),
            "--nodes-dir",
            str(nodes_dir),
        ]
    )
    assert rc == 0

    # Export using bundle UUID for root (first entry) to ensure projection UUIDs resolve.
    bundle_yaml.write_text(proposal.bundle.__dict__.__repr__(), encoding="utf-8")
    bundle_yaml.write_text(json.dumps(proposal.bundle.__dict__), encoding="utf-8")
    bundle_yaml.write_text(
        "\n".join(
            [
                f"id: {proposal.bundle.id}",
                f"name: {proposal.bundle.name}",
                "nodes:",
                *[f"  - {node['id']}" for node in proposal.nodes[:2]],
                "edges:",
                *[f"  - {edge['id']}" for edge in proposal.edges[:2]],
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
    output = export_path.read_text(encoding="utf-8")
    assert "# Title" in output
