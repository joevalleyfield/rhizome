from __future__ import annotations

import json
from pathlib import Path
from typing import Dict

from rhizome.graph import BackboneGraph, GraphEdge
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


def _graph_with_meta(node_id: str, meta: MetaSection) -> BackboneGraph:
    graph = BackboneGraph()
    node = Node(
        type="annotation",
        id=node_id,
        name=None,
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="text", content="payload"),
        meta=meta,
    )
    graph.nodes[node_id] = node
    return graph


def _graph_with_edge(edge_id: str, projection: Dict[str, object] | None = None, meta: Dict[str, object] | None = None) -> BackboneGraph:
    graph = BackboneGraph()

    node_a = Node(
        type="annotation",
        id="node:edge/a",
        name=None,
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="text", content="left"),
        meta=MetaSection(tags=["left"]),
    )
    node_b = Node(
        type="annotation",
        id="node:edge/b",
        name=None,
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="text", content="right"),
        meta=MetaSection(tags=["right"]),
    )

    graph.nodes[node_a.id] = node_a
    graph.nodes[node_b.id] = node_b
    graph.edges[edge_id] = GraphEdge(
        id=edge_id,
        type="semantic",
        from_id=node_a.id,
        to_id=node_b.id,
        projection=projection,
        meta=meta,
    )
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
    assert diff["node_structure_changes"] == {"cell:nb-test/c1": ["body"]}
    assert diff["node_meta_changes"] == {}
    assert diff["edge_structure_changes"] == {}
    assert diff["edge_meta_changes"] == {}

    # JSON serialization should be deterministic for CLI output.
    serialized = json.dumps(diff, sort_keys=True)
    assert "cell:nb-test/c2" in serialized


def test_snapshot_diff_reports_node_meta_changes(tmp_path: Path) -> None:
    snap_a = tmp_path / "meta_a.json"
    snap_b = tmp_path / "meta_b.json"

    graph_a = _graph_with_meta(
        "node:meta",
        MetaSection(
            tags=["alpha"],
            projection_hints={"source": "projection", "slug": "first"},
        ),
    )
    graph_b = _graph_with_meta(
        "node:meta",
        MetaSection(
            tags=["beta"],
            projection_hints={"source": "projection", "slug": "second"},
        ),
    )

    save_snapshot(graph_a, snap_a)
    save_snapshot(graph_b, snap_b)

    diff = diff_snapshots(snap_a, snap_b)

    assert diff["added_nodes"] == []
    assert diff["removed_nodes"] == []
    assert diff["changed_nodes"] == ["node:meta"]
    assert diff["node_structure_changes"] == {}
    assert diff["node_meta_changes"]["node:meta"]["projection_hints"]["slug"] == {
        "before": "first",
        "after": "second",
    }
    assert diff["node_meta_changes"]["node:meta"]["tags"] == {
        "before": ["alpha"],
        "after": ["beta"],
    }
    assert diff["edge_structure_changes"] == {}
    assert diff["edge_meta_changes"] == {}


def test_snapshot_diff_reports_edge_projection_metadata_changes(tmp_path: Path) -> None:
    snap_a = tmp_path / "edge_a.json"
    snap_b = tmp_path / "edge_b.json"

    graph_a = _graph_with_edge(
        "edge:meta",
        projection={"source": "projection", "slug": "edge-first"},
    )
    graph_b = _graph_with_edge(
        "edge:meta",
        projection={"source": "projection", "slug": "edge-second"},
    )

    save_snapshot(graph_a, snap_a)
    save_snapshot(graph_b, snap_b)

    diff = diff_snapshots(snap_a, snap_b)

    assert diff["added_nodes"] == []
    assert diff["removed_nodes"] == []
    assert diff["changed_nodes"] == []
    assert diff["node_structure_changes"] == {}
    assert diff["node_meta_changes"] == {}
    assert diff["changed_edges"] == ["edge:meta"]
    assert diff["edge_structure_changes"] == {}
    assert diff["edge_meta_changes"]["edge:meta"]["projection"]["slug"] == {
        "before": "edge-first",
        "after": "edge-second",
    }
    assert diff["edge_meta_changes"]["edge:meta"].get("meta") is None


def test_snapshot_diff_reports_edge_meta_changes(tmp_path: Path) -> None:
    snap_a = tmp_path / "edge_meta_a.json"
    snap_b = tmp_path / "edge_meta_b.json"

    graph_a = _graph_with_edge(
        "edge:meta",
        meta={"tags": ["provenance"], "actor": "manual"},
    )
    graph_b = _graph_with_edge(
        "edge:meta",
        meta={"tags": ["provenance", "review"], "actor": "manual"},
    )

    save_snapshot(graph_a, snap_a)
    save_snapshot(graph_b, snap_b)

    diff = diff_snapshots(snap_a, snap_b)

    assert diff["changed_edges"] == ["edge:meta"]
    assert diff["edge_structure_changes"] == {}
    assert diff["edge_meta_changes"]["edge:meta"]["meta"]["tags"] == {
        "before": ["provenance"],
        "after": ["provenance", "review"],
    }
