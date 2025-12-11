from __future__ import annotations

import json
from pathlib import Path

from rhizome.canonical_snapshot import snapshot_id_from_snapshot
from rhizome.graph import BackboneGraph
from rhizome.snapshot import snapshot_dict
from rhizome_tui.substrate import SnapshotSource


def test_snapshot_source_exposes_snapshot_id(tmp_path: Path) -> None:
    graph = BackboneGraph()
    payload = snapshot_dict(graph)
    snapshot_path = tmp_path / "snapshot.json"
    snapshot_path.write_text(json.dumps(payload), encoding="utf-8")

    frame = SnapshotSource(snapshot_path).load()

    expected = snapshot_id_from_snapshot(payload)
    assert frame.snapshot_id == expected
