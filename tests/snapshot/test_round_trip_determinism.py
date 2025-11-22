from __future__ import annotations

from pathlib import Path

from rhizome.event_log import replay_events
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.snapshot import load_snapshot, save_snapshot


def test_snapshot_round_trip_deterministic(tmp_path: Path) -> None:
    log_path = Path("tests/data/events/simple_flow.jsonl")
    graph = reduce_events(BackboneGraph(), replay_events(log_path))

    snapshot_path = tmp_path / "snapshot.json"
    save_snapshot(graph, snapshot_path)
    first = snapshot_path.read_text(encoding="utf-8")

    reloaded = load_snapshot(snapshot_path)
    snapshot_path.unlink()
    save_snapshot(reloaded, snapshot_path)
    second = snapshot_path.read_text(encoding="utf-8")

    assert first == second, "snapshot serialization should be deterministic across round-trips"
