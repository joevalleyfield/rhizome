from __future__ import annotations

from pathlib import Path

from rhizome.canonical_snapshot import canonicalize_epoch_header, canonicalize_snapshot, epoch_id_from_header, snapshot_id_from_snapshot
from rhizome.event_log import replay_events
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.snapshot import load_snapshot, save_snapshot, snapshot_dict, snapshot_with_identity


def _build_graph() -> BackboneGraph:
    log_path = Path("tests/data/events/simple_flow.jsonl")
    return reduce_events(BackboneGraph(), replay_events(log_path))


def test_snapshot_identity_embedded_and_matches_canonical_bytes(tmp_path: Path) -> None:
    graph = _build_graph()
    base_snapshot = snapshot_dict(graph)

    with_identity = snapshot_with_identity(graph)
    assert "identity" in with_identity
    snapshot_block = with_identity["identity"]["snapshot"]

    expected_canonical = canonicalize_snapshot(base_snapshot)
    expected_id = snapshot_id_from_snapshot(base_snapshot)

    assert snapshot_block["canonical_bytes"] == expected_canonical.decode("utf-8")
    assert snapshot_block["snapshot_id"] == expected_id

    out_path = tmp_path / "snapshot.json"
    save_snapshot(graph, out_path)

    # Identity metadata should not affect load; round-trip remains intact.
    loaded = load_snapshot(out_path)
    assert set(loaded.nodes.keys()) == set(graph.nodes.keys())
    assert set(loaded.edges.keys()) == set(graph.edges.keys())


def test_snapshot_identity_can_include_epoch_metadata() -> None:
    graph = _build_graph()
    base_snapshot = snapshot_dict(graph)
    snapshot_id = snapshot_id_from_snapshot(base_snapshot)

    epoch_header = {
        "schema_version": "backbone_epoch:v0",
        "snapshot_id": snapshot_id,
        "generated_at": "2025-01-01T00:00:00Z",
        "provenance": {"source": "test"},
    }

    with_identity = snapshot_with_identity(graph, epoch_header=epoch_header)
    epoch_block = with_identity["identity"]["epoch"]

    expected_canonical = canonicalize_epoch_header(epoch_header)
    expected_epoch_id = epoch_id_from_header(epoch_header)

    assert epoch_block["header"] == epoch_header
    assert epoch_block["canonical_bytes"] == expected_canonical.decode("utf-8")
    assert epoch_block["epoch_id"] == expected_epoch_id
