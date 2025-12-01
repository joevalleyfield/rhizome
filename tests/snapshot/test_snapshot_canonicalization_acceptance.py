from __future__ import annotations

import json
from collections import OrderedDict
from pathlib import Path

from rhizome.event_log import replay_events
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.snapshot import save_snapshot

SNAPSHOT_LOG = Path("tests/data/events/simple_flow.jsonl")
GOLDEN_SNAPSHOT = Path("tests/data/snapshot/canonical_simple_flow.json")


def _generate_snapshot(tmp_path: Path) -> Path:
    graph = reduce_events(BackboneGraph(), replay_events(SNAPSHOT_LOG))
    snapshot_path = tmp_path / "snapshot.json"
    save_snapshot(graph, snapshot_path)
    return snapshot_path


def _load_ordered(path: Path) -> OrderedDict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=OrderedDict)


def test_snapshot_matches_golden(tmp_path: Path) -> None:
    generated = _generate_snapshot(tmp_path).read_text(encoding="utf-8")
    expected = GOLDEN_SNAPSHOT.read_text(encoding="utf-8")
    assert generated == expected


def test_snapshot_orders_nodes_and_edges(tmp_path: Path) -> None:
    snapshot = _load_ordered(_generate_snapshot(tmp_path))
    node_ids = list(snapshot["nodes"].keys())
    assert node_ids == sorted(node_ids)
    edge_ids = list(snapshot["edges"].keys())
    assert edge_ids == sorted(edge_ids)


def test_projection_metadata_shape_and_order(tmp_path: Path) -> None:
    snapshot = _load_ordered(_generate_snapshot(tmp_path))
    canonical_meta_keys = ["tags", "projection_hints"]
    canonical_projection_hints = ["source", "path", "anchor", "slug", "uuid"]
    canonical_edge_projection = ["source", "path", "anchor", "uuid"]

    for node in snapshot["nodes"].values():
        meta = node["meta"]
        assert list(meta.keys()) == canonical_meta_keys
        assert list(meta["projection_hints"].keys()) == canonical_projection_hints

    for edge in snapshot["edges"].values():
        projection = edge["projection"]
        assert list(projection.keys()) == canonical_edge_projection
