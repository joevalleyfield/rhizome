"""Snapshot utilities for BackboneGraph state."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Dict, List

from .graph import BackboneGraph, GraphEdge
from .nodes import BodySection, MetaSection, Node, Port, SemanticEdge, SemanticSection


def save_snapshot(graph: BackboneGraph, path: Path) -> None:
    """Serialize graph state to a deterministic JSON snapshot."""
    data = snapshot_dict(graph)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True), encoding="utf-8")


def load_snapshot(path: Path) -> BackboneGraph:
    """Load a graph snapshot from JSON."""
    loaded = json.loads(path.read_text(encoding="utf-8"))
    graph = BackboneGraph()

    for node_id, mapping in loaded.get("nodes", {}).items():
        graph.nodes[node_id] = _node_from_mapping(mapping)

    for edge_id, mapping in loaded.get("edges", {}).items():
        graph.edges[edge_id] = _edge_from_mapping(mapping)

    return graph


def diff_snapshots(path_a: Path, path_b: Path) -> Dict[str, object]:
    """Return a simple diff between two snapshots.

    The diff is structural: added/removed/changed nodes and edges. Cell nodes
    are treated like any other node; callers can inspect ``body`` for cell
    content or execution history.
    """

    snap_a = load_snapshot(path_a)
    snap_b = load_snapshot(path_b)

    nodes_a = {nid: _node_to_mapping(node) for nid, node in sorted(snap_a.nodes.items())}
    nodes_b = {nid: _node_to_mapping(node) for nid, node in sorted(snap_b.nodes.items())}

    edges_a = {eid: _edge_to_mapping(edge) for eid, edge in sorted(snap_a.edges.items())}
    edges_b = {eid: _edge_to_mapping(edge) for eid, edge in sorted(snap_b.edges.items())}

    added_nodes = sorted(set(nodes_b) - set(nodes_a))
    removed_nodes = sorted(set(nodes_a) - set(nodes_b))
    changed_nodes: List[str] = [
        nid for nid in sorted(set(nodes_a) & set(nodes_b)) if nodes_a[nid] != nodes_b[nid]
    ]

    added_edges = sorted(set(edges_b) - set(edges_a))
    removed_edges = sorted(set(edges_a) - set(edges_b))
    changed_edges: List[str] = [
        eid for eid in sorted(set(edges_a) & set(edges_b)) if edges_a[eid] != edges_b[eid]
    ]

    return {
        "added_nodes": added_nodes,
        "removed_nodes": removed_nodes,
        "changed_nodes": changed_nodes,
        "added_edges": added_edges,
        "removed_edges": removed_edges,
        "changed_edges": changed_edges,
    }


def _node_to_mapping(node: Node) -> Dict[str, object]:
    data: Dict[str, object] = {
        "type": node.type,
        "id": node.id,
        "name": node.name,
        "semantic": {
            "inputs": [asdict(port) for port in node.semantic.inputs],
            "outputs": [asdict(port) for port in node.semantic.outputs],
            "edges": [asdict(edge) for edge in node.semantic.edges],
        },
        "body": {
            "format": node.body.format,
            "content": node.body.content,
        },
        "meta": {
            "tags": list(node.meta.tags),
            **({"created": node.meta.created} if node.meta.created else {}),
            **({"modified": node.meta.modified} if node.meta.modified else {}),
            **({"order": node.meta.order} if node.meta.order is not None else {}),
            **({"role": node.meta.role} if node.meta.role is not None else {}),
            **({"state": node.meta.state} if node.meta.state is not None else {}),
            **({"thread": node.meta.thread} if node.meta.thread is not None else {}),
            **({"projection_hints": node.meta.projection_hints} if node.meta.projection_hints else {}),
            **({"lineage": node.meta.lineage} if node.meta.lineage else {}),
        },
    }
    if data["name"] is None:
        del data["name"]
    return data


def _edge_to_mapping(edge: GraphEdge) -> Dict[str, object]:
    data: Dict[str, object] = {
        "id": edge.id,
        "type": edge.type,
        "from": edge.from_id,
        "to": edge.to_id,
    }
    if edge.role is not None:
        data["role"] = edge.role
    if getattr(edge, "projection", None):
        data["projection"] = edge.projection
    return data


def _node_from_mapping(mapping: Dict[str, object]) -> Node:
    semantic_raw: Dict[str, object] = mapping.get("semantic", {}) if isinstance(mapping.get("semantic"), dict) else {}
    inputs = [
        Port(
            name=str(item.get("name")),
            type=str(item.get("type")) if item.get("type") is not None else None,
            description=str(item.get("description")) if item.get("description") is not None else None,
        )
        for item in semantic_raw.get("inputs", []) or []
    ]
    outputs = [
        Port(
            name=str(item.get("name")),
            type=str(item.get("type")) if item.get("type") is not None else None,
            description=str(item.get("description")) if item.get("description") is not None else None,
        )
        for item in semantic_raw.get("outputs", []) or []
    ]
    edges = [
        SemanticEdge(
            kind=item.get("kind", "semantic"),
            to=str(item.get("to")),
            role=str(item.get("role")) if item.get("role") is not None else None,
        )
        for item in semantic_raw.get("edges", []) or []
    ]
    semantic = SemanticSection(inputs=inputs, outputs=outputs, edges=edges)

    body_raw: Dict[str, object] = mapping.get("body", {}) if isinstance(mapping.get("body"), dict) else {}
    raw_content = body_raw.get("content", "")
    if isinstance(raw_content, (dict, list)):
        content_value: object = raw_content
    else:
        content_value = str(raw_content)
    body = BodySection(format=str(body_raw.get("format", "")), content=content_value)

    meta_raw: Dict[str, object] = mapping.get("meta", {}) if isinstance(mapping.get("meta"), dict) else {}
    tags = [str(tag) for tag in meta_raw.get("tags", []) or []]
    order_raw = meta_raw.get("order") if isinstance(meta_raw, dict) else None
    order_value: Dict[str, object] | None
    if isinstance(order_raw, dict):
        cleaned: Dict[str, object] = {}
        if isinstance(order_raw.get("position"), int):
            cleaned["position"] = order_raw["position"]
        if isinstance(order_raw.get("key"), str):
            cleaned["key"] = order_raw["key"]
        order_value = cleaned if cleaned else None
    else:
        order_value = None

    projection_hints = meta_raw.get("projection_hints") if isinstance(meta_raw.get("projection_hints"), dict) else None
    lineage_value = meta_raw.get("lineage") if isinstance(meta_raw.get("lineage"), dict) else None

    meta = MetaSection(
        tags=tags,
        created=str(meta_raw["created"]) if "created" in meta_raw else None,
        modified=str(meta_raw["modified"]) if "modified" in meta_raw else None,
        order=order_value,
        role=str(meta_raw["role"]) if "role" in meta_raw and meta_raw["role"] is not None else None,
        state=str(meta_raw["state"]) if "state" in meta_raw and meta_raw["state"] is not None else None,
        thread=str(meta_raw["thread"]) if "thread" in meta_raw and meta_raw["thread"] is not None else None,
        projection_hints=projection_hints,
        lineage=lineage_value,
    )

    return Node(
        type=str(mapping.get("type")),
        id=str(mapping.get("id")),
        name=str(mapping["name"]) if "name" in mapping else None,
        semantic=semantic,
        body=body,
        meta=meta,
    )


def snapshot_dict(graph: BackboneGraph) -> Dict[str, object]:
    """Return a deterministic snapshot mapping for a graph."""

    return {
        "nodes": {node_id: _node_to_mapping(node) for node_id, node in sorted(graph.nodes.items())},
        "edges": {edge_id: _edge_to_mapping(edge) for edge_id, edge in sorted(graph.edges.items())},
    }


def snapshot_to_json(graph: BackboneGraph) -> str:
    """Return a prettified JSON representation of a snapshot."""

    return json.dumps(snapshot_dict(graph), sort_keys=True, ensure_ascii=True, indent=2)


def _edge_from_mapping(mapping: Dict[str, object]) -> GraphEdge:
    return GraphEdge(
        id=str(mapping.get("id")),
        type=str(mapping.get("type")),
        from_id=str(mapping.get("from")),
        to_id=str(mapping.get("to")),
        role=str(mapping.get("role")) if mapping.get("role") is not None else None,
        projection=mapping.get("projection") if isinstance(mapping.get("projection"), dict) else None,
    )
