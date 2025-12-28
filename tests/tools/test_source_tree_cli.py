from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from dataclasses import asdict

from rhizome.nodes import Node, MetaSection, BodySection, SemanticSection, SemanticEdge
from rhizome.snapshot import save_snapshot
from rhizome.graph import BackboneGraph
from rhizome.event_log import append_events
from rhizome.projection.source_tree import META_SUFFIX, CONTENT_MARKER
from rhizome.workspace import RHIZOME_ROOT_MARKER, write_default_workspace_configuration


def _write_sample_node(nodes_dir: Path) -> None:
    nodes_dir.mkdir(parents=True, exist_ok=True)
    node_path = nodes_dir / f"sample{META_SUFFIX}"
    content_path = nodes_dir / f"sample{CONTENT_MARKER}md"
    node = Node(
        id="n1",
        type="definition",
        name="sample",
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="markdown", content="hello"),
        meta=MetaSection(tags=[], projection_hints={"source": "source_tree", "path": f"nodes/sample{META_SUFFIX}", "anchor": "sample", "uuid": "n1"}),
    )
    node_path.write_text(json.dumps(asdict(node), indent=2), encoding="utf-8")
    content_path.write_text("hello", encoding="utf-8")


def test_source_tree_snapshot_outputs_ids(tmp_path: Path) -> None:
    (tmp_path / RHIZOME_ROOT_MARKER).mkdir(exist_ok=True)
    ((tmp_path / RHIZOME_ROOT_MARKER) / "manifest.json").write_text('{"format": "rhizome-workspace", "version": 1}\n', encoding="utf-8")
    write_default_workspace_configuration(tmp_path)
    nodes_dir = tmp_path / "nodes"
    log_path = tmp_path / "events.jsonl"
    snapshot_path = tmp_path / "snapshot.json"
    manifest_path = tmp_path / "manifest.json"

    _write_sample_node(nodes_dir)

    # Pre-seed a log so apply can append.
    graph = BackboneGraph()
    append_events(log_path, [])
    manifest = {"entries": [{"old_snapshot_id": "rh:snap:500416b0ae17bd99b8001c2a7f8715c809bc3c9a04a9978740d9fa11f89e2fdb", "new_snapshot_id": "rh:snap:rewritten"}]}
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    result = subprocess.run(
        [
            "python",
            "-m",
            "rhizome.tools.source_tree",
            "--nodes-dir",
            str(nodes_dir),
            "--log",
            str(log_path),
            "--snapshot",
            str(snapshot_path),
            "--rewrite-manifest",
            str(manifest_path),
            "--apply",
            "--import",
        ],
        check=True,
        capture_output=True,
        text=True,
        cwd=tmp_path,
    )
    output = result.stdout.strip().splitlines()
    assert any(line.startswith("SnapshotId: ") for line in output)
    assert any(line.startswith("Resolved SnapshotId:") for line in output)
