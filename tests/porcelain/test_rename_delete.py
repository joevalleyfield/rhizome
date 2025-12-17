from __future__ import annotations

from pathlib import Path

from rhizome.porcelain.cli import main as porcelain_main
from rhizome.event_log import replay_events
from rhizome.graph import BackboneGraph, reduce_events


def test_rename_appends_update_event_and_moves_file(tmp_path: Path) -> None:
    nodes_dir = tmp_path / "nodes"
    log_path = tmp_path / "events.jsonl"
    md_path = tmp_path / "nodes.md"
    md_path.write_text("# old-name\n", encoding="utf-8")

    porcelain_main(
        [
            "bundle",
            "accept",
            "--from-md",
            str(md_path),
            "--apply",
            "--nodes-dir",
            str(nodes_dir),
            "--log",
            str(log_path),
        ]
    )

    rc_rename = porcelain_main(
        [
            "rename",
            "--nodes-dir",
            str(nodes_dir),
            "--log",
            str(log_path),
            "old-name",
            "new-name",
        ]
    )
    assert rc_rename == 0

    assert not (nodes_dir / "old-name.meta.yaml").exists()
    assert (nodes_dir / "new-name.meta.yaml").exists()

    events = list(replay_events(log_path))
    assert events[-1].type == "node_updated"
    assert events[-1].payload["node"]["name"] == "new-name"  # type: ignore[index]


def test_delete_removes_node_and_emits_edge_deletes(tmp_path: Path) -> None:
    nodes_dir = tmp_path / "nodes"
    log_path = tmp_path / "events.jsonl"
    md_path = tmp_path / "nodes.md"
    md_path.write_text("# source\n\nuses: target\n\n# target\n", encoding="utf-8")

    # Create two nodes and link them so we have an edge to delete.
    porcelain_main(
        [
            "bundle",
            "accept",
            "--from-md",
            str(md_path),
            "--apply",
            "--nodes-dir",
            str(nodes_dir),
            "--log",
            str(log_path),
        ]
    )

    rc_delete = porcelain_main(
        [
            "delete",
            "--nodes-dir",
            str(nodes_dir),
            "--log",
            str(log_path),
            "--force",
            "source",
        ]
    )
    assert rc_delete == 0

    assert not (nodes_dir / "source.meta.yaml").exists()
    events = list(replay_events(log_path))
    assert events[-2].type == "edge_deleted"
    assert events[-1].type == "node_deleted"

    graph = reduce_events(BackboneGraph(), events)
    assert "source" not in [n.name for n in graph.nodes.values()]
    # Target remains after deleting source (lookup by name).
    assert any(node.name == "target" for node in graph.nodes.values())


def test_delete_requires_force_when_edges_present(tmp_path: Path) -> None:
    nodes_dir = tmp_path / "nodes"
    log_path = tmp_path / "events.jsonl"
    md_path = tmp_path / "nodes.md"
    md_path.write_text("# source\n\nuses: target\n\n# target\n", encoding="utf-8")

    porcelain_main(
        [
            "bundle",
            "accept",
            "--from-md",
            str(md_path),
            "--apply",
            "--nodes-dir",
            str(nodes_dir),
            "--log",
            str(log_path),
        ]
    )

    rc_delete = porcelain_main(
        [
            "delete",
            "--nodes-dir",
            str(nodes_dir),
            "--log",
            str(log_path),
            "source",
        ]
    )
    assert rc_delete != 0
    assert (nodes_dir / "source.meta.yaml").exists()
