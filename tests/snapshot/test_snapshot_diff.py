from __future__ import annotations

import json
from pathlib import Path

from rhizome.graph import BackboneGraph
from rhizome.nodes import BodySection, MetaSection, Node, SemanticSection
from rhizome.snapshot import diff_snapshots, save_snapshot


def _graph_with_cell(node_id: str, order: int, outputs: bool = False) -> BackboneGraph:
    graph = BackboneGraph()
    content = {
        "cell": {
            "id": node_id,
            "notebook_id": "nb-test",
            "cell_id": node_id.split("/")[-1],
            "cell_type": "code",
            "language": "python",
            "source": "x = 1",
            "metadata": {"order": order},
            **({"outputs": [{"type": "stream", "text": "ok"}]} if outputs else {}),
        }
    }
    node = Node(
        type="annotation",
        id=node_id,
        name=None,
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="cell", content=content),
        meta=MetaSection(tags=["notebook:nb-test"], order=order),
    )
    graph.nodes[node_id] = node
    return graph


def test_snapshot_diff_detects_added_removed_changed(tmp_path: Path) -> None:
    snap_a = tmp_path / "a.json"
    snap_b = tmp_path / "b.json"

    graph_a = _graph_with_cell("cell:nb-test/c1", order=0, outputs=False)
    graph_b = _graph_with_cell("cell:nb-test/c1", order=0, outputs=True)
    graph_b.nodes["cell:nb-test/c2"] = _graph_with_cell("cell:nb-test/c2", order=1).nodes[
        "cell:nb-test/c2"
    ]

    save_snapshot(graph_a, snap_a)
    save_snapshot(graph_b, snap_b)

    diff = diff_snapshots(snap_a, snap_b)

    assert diff["added_nodes"] == ["cell:nb-test/c2"]
    assert diff["removed_nodes"] == []
    assert diff["changed_nodes"] == ["cell:nb-test/c1"]
    assert diff["added_edges"] == []
    assert diff["removed_edges"] == []
    assert diff["changed_edges"] == []

    # JSON serialization should be deterministic for CLI output.
    serialized = json.dumps(diff, sort_keys=True)
    assert "cell:nb-test/c2" in serialized
