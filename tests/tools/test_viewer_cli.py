from __future__ import annotations

import json
import subprocess
from pathlib import Path

from rhizome.snapshot import save_snapshot
from rhizome.graph import BackboneGraph
from rhizome.event_log import append_events, replay_events
from rhizome.graph import reduce_events
from dataclasses import asdict

from rhizome.nodes import Node, BodySection, MetaSection, SemanticSection


def _write_snapshot(tmp_path: Path) -> Path:
    log_path = tmp_path / "events.jsonl"
    graph = BackboneGraph()
    node = Node(
        id="n1",
        type="definition",
        name="node-1",
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="text", content=""),
        meta=MetaSection(tags=[]),
    )
    event = {
        "id": "evt-1",
        "ts": "2024-01-01T00:00:00Z",
        "type": "node_created",
        "actor": None,
        "context": None,
        "payload": {"node": asdict(node)},
    }
    append_events(log_path, [event])
    reduce_events(graph, replay_events(log_path))
    snapshot_path = tmp_path / "snapshot.json"
    save_snapshot(graph, snapshot_path)
    return snapshot_path


def test_viewer_graph_displays_snapshot_ids(tmp_path: Path) -> None:
    snapshot_path = _write_snapshot(tmp_path)
    manifest_path = tmp_path / "manifest.json"
    manifest = {"entries": [{"old_snapshot_id": "rh:snap:f7d5a9a4b228277176e73a2033fcd69bf39c2df21b0ef328d8867e9ba206a74d", "new_snapshot_id": "rh:snap:rewritten"}]}
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    result = subprocess.run(
        [
            "python",
            "-m",
            "rhizome.tools.viewer",
            "graph",
            "--snapshot",
            str(snapshot_path),
            "--rewrite-manifest",
            str(manifest_path),
        ],
        check=True,
        capture_output=True,
        text=True,
        cwd=tmp_path,
    )
    output = result.stdout.strip().splitlines()
    assert any(line.startswith("SnapshotId: rh:snap:") for line in output)
    assert any(line.startswith("Resolved SnapshotId:") for line in output)
