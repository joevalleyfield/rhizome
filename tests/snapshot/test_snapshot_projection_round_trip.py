from __future__ import annotations

from pathlib import Path

from rhizome.event_log import replay_events
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.snapshot import load_snapshot, save_snapshot


def test_snapshot_preserves_projection_metadata(tmp_path: Path) -> None:
    log_path = Path("tests/viewer/annotations/events.jsonl")
    graph = reduce_events(BackboneGraph(), replay_events(log_path))

    snap_path = tmp_path / "snap.json"
    save_snapshot(graph, snap_path)

    restored = load_snapshot(snap_path)

    for edge_id, edge in graph.edges.items():
        restored_edge = restored.edges.get(edge_id)
        assert restored_edge is not None
        assert restored_edge.projection == edge.projection

    for node_id, node in graph.nodes.items():
        restored_node = restored.nodes.get(node_id)
        assert restored_node is not None
        assert restored_node.meta.projection_hints == node.meta.projection_hints
