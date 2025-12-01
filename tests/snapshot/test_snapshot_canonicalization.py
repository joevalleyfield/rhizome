from __future__ import annotations

import json
from collections import OrderedDict
from pathlib import Path

from rhizome.graph import BackboneGraph, GraphEdge
from rhizome.nodes import BodySection, MetaSection, Node, SemanticSection
from rhizome.snapshot import save_snapshot


def test_snapshot_maintains_canonical_metadata_order(tmp_path: Path) -> None:
    graph = BackboneGraph()
    projection_hints = {
        "path": "docs/spec.md",
        "anchor": "spec-anchor",
        "source": "markdown",
        "slug": "spec-anchor",
        "uuid": "hint-uuid",
        "sheet": "Sheet A",
        "cell_path": "sheet:1",
        "thread": "hint-thread",
        "order": {"key": "hint-key", "position": 5},
        "projection_type": "annotation",
        "projection_order": 3,
        "projection_id": "hint-projection",
        "custom_hint": "value",
    }
    node_meta = MetaSection(
        tags=["metadata"],
        created="2025-01-01T00:00:00Z",
        modified="2025-01-02T00:00:00Z",
        role="comment",
        state="draft",
        thread="meta-thread",
        projection_hints=projection_hints,
        order={"key": "node-order", "position": 1},
        lineage={"thread": "line-thread", "parent": "line-parent"},
    )
    node = Node(
        type="annotation",
        id="canonical-node",
        name="Canonical",
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="markdown", content="canonical"),
        meta=node_meta,
    )
    graph.add_node(node)

    edge_projection = {
        "source": "manual",
        "origin": "fallback",
        "path": "docs/spec.md",
        "anchor": "edge-anchor",
        "slug": "edge-slug",
        "uuid": "edge-uuid",
        "sheet": "Sheet B",
        "cell_path": "sheet:2",
        "thread": "edge-thread",
        "order": {"key": "edge-order", "position": 2},
        "projection_type": "structural",
        "projection_order": 7,
        "projection_id": "edge-proj",
        "custom_projection": "value",
    }
    edge = GraphEdge(
        id="edge-canonical",
        type="annotation",
        from_id=node.id,
        to_id=node.id,
        role="self",
        projection=edge_projection,
    )
    graph.add_edge(edge)

    snapshot_path = tmp_path / "snapshot.json"
    save_snapshot(graph, snapshot_path)

    with snapshot_path.open(encoding="utf-8") as handle:
        snapshot = json.load(handle, object_pairs_hook=OrderedDict)

    meta_block = snapshot["nodes"][node.id]["meta"]
    assert list(meta_block.keys()) == [
        "tags",
        "created",
        "modified",
        "role",
        "state",
        "thread",
        "projection_hints",
        "order",
        "lineage",
    ]
    projection_hint_keys = list(meta_block["projection_hints"].keys())
    assert projection_hint_keys == [
        "source",
        "path",
        "anchor",
        "slug",
        "uuid",
        "sheet",
        "cell_path",
        "thread",
        "order",
        "projection_type",
        "projection_order",
        "projection_id",
        "custom_hint",
    ]
    assert list(meta_block["projection_hints"]["order"].keys()) == ["position", "key"]
    assert list(meta_block["order"].keys()) == ["position", "key"]
    assert list(meta_block["lineage"].keys()) == ["parent", "thread"]

    edge_block = snapshot["edges"][edge.id]
    assert list(edge_block.keys()) == ["id", "type", "from", "to", "role", "projection"]
    edge_projection_keys = list(edge_block["projection"].keys())
    assert edge_projection_keys == [
        "source",
        "origin",
        "path",
        "anchor",
        "slug",
        "uuid",
        "sheet",
        "cell_path",
        "thread",
        "order",
        "projection_type",
        "projection_order",
        "projection_id",
        "custom_projection",
    ]
    assert list(edge_block["projection"]["order"].keys()) == ["position", "key"]
