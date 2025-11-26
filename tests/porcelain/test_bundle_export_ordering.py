from __future__ import annotations

import json
from pathlib import Path

import yaml

from rhizome.markdown import parse_markdown_bundle
from rhizome.porcelain.cli import main as porcelain_main


def test_export_falls_back_to_name_sort_without_next_edges(tmp_path: Path) -> None:
    md_path = Path("tests/data/markdown/multi_level.md")
    proposal = parse_markdown_bundle(md_path)

    # Drop next edges to force fallback ordering.
    proposal.edges = [e for e in proposal.edges if e.get("role") != "next"]
    proposal.bundle.edges = [e["id"] for e in proposal.edges]

    proposal_path = tmp_path / "proposal.json"
    proposal_path.write_text(
        json.dumps(
            {
                "bundle": proposal.bundle.__dict__,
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

    nodes_dir = tmp_path / "nodes"
    log_path = tmp_path / "events.jsonl"
    bundle_yaml = tmp_path / "bundle.yaml"
    bundle_yaml.write_text(yaml.safe_dump(proposal.bundle.__dict__), encoding="utf-8")
    export_path = tmp_path / "exported.md"

    # Apply without next edges; section edges remain.
    assert (
        porcelain_main(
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
        == 0
    )

    assert (
        porcelain_main(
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
        == 0
    )

    output = export_path.read_text(encoding="utf-8")
    # Ensure Section One appears before Section Two despite missing next edges.
    assert "## Section One" in output
    assert "## Section Two" in output
    assert output.index("## Section One") < output.index("## Section Two")
