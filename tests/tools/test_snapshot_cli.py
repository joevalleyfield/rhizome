from __future__ import annotations

import json
import subprocess
from pathlib import Path

from rhizome.event_log import append_events
from rhizome.graph import BackboneGraph
from rhizome.nodes import Node, BodySection, MetaSection, SemanticSection
from dataclasses import asdict
from rhizome.snapshot import snapshot_dict


def _write_log(log_path: Path) -> None:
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


def test_snapshot_save_prints_ids(tmp_path: Path) -> None:
    log_path = tmp_path / "events.jsonl"
    snapshot_path = tmp_path / "snapshot.json"
    manifest_path = tmp_path / "manifest.json"

    _write_log(log_path)
    # manifest rewrites the expected SnapshotId to a new value
    manifest = {"entries": [{"old_snapshot_id": "rh:snap:3758ac2aca6d959392ff117212cc70912e01cad9486dd5523e3669b29dc9a2f3", "new_snapshot_id": "rh:snap:rewritten"}]}
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    result = subprocess.run(
        [
            "python",
            "-m",
            "rhizome.tools.snapshot",
            "save",
            "--log",
            str(log_path),
            "--out",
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
    assert "Resolved SnapshotId: rh:snap:rewritten" in output
