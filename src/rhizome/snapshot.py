"""Snapshot utilities for BackboneGraph state."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

from rhizome.canonical_snapshot import CANONICAL_VERSION, epoch_identity, snapshot_identity
from .graph import BackboneGraph, GraphEdge
from .nodes import BodySection, MetaSection, Node, Port, SemanticEdge, SemanticSection


_CANONICAL_META_KEYS: Tuple[str, ...] = (
    "tags",
    "created",
    "modified",
    "role",
    "state",
    "thread",
    "projection_hints",
    "order",
    "lineage",
)
_PROJECTION_HINT_KEYS: Tuple[str, ...] = (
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
)
_EDGE_PROJECTION_KEYS: Tuple[str, ...] = (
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
)

_NODE_STRUCTURE_FIELDS: Tuple[str, ...] = ("type", "name", "semantic", "body")
_EDGE_STRUCTURE_FIELDS: Tuple[str, ...] = ("type", "from", "to", "role")


def _canonical_order_mapping(raw: Dict[str, object]) -> Dict[str, object]:
    """Emit order sub-blocks with deterministic key ordering."""

    ordering: Dict[str, object] = {}
    for key in ("position", "key"):
        if key in raw:
            ordering[key] = raw[key]
    return ordering


def _canonical_lineage_mapping(raw: Dict[str, object]) -> Dict[str, object]:
    """Reorder lineage payload to keep parent/thread keys consistent."""

    lineage: Dict[str, object] = {}
    if "parent" in raw and raw["parent"] is not None:
        lineage["parent"] = raw["parent"]
    if "thread" in raw and raw["thread"] is not None:
        lineage["thread"] = raw["thread"]
    # Preserve any additional lineage keys deterministically.
    for key in sorted(k for k in raw if k not in {"parent", "thread"}):
        if raw[key] is not None:
            lineage[key] = raw[key]
    return lineage


def _canonical_projection_mapping(
    raw: Dict[str, object], canonical_keys: Tuple[str, ...]
) -> Dict[str, object]:
    """Reorder projection metadata keys to that canonical list."""

    normalized = dict(raw)
    projection: Dict[str, object] = {}
    handled: set[str] = set()

    for key in canonical_keys:
        if key not in normalized:
            continue
        handled.add(key)
        value = normalized[key]
        projection[key] = (
            _canonical_order_mapping(value) if key == "order" and isinstance(value, dict) else value
        )

    for key in sorted(k for k in normalized if k not in handled):
        value = normalized[key]
        projection[key] = (
            _canonical_order_mapping(value) if key == "order" and isinstance(value, dict) else value
        )

    return projection


def _canonical_meta_mapping(meta: MetaSection) -> Dict[str, object]:
    """Serialize the meta section with deterministic field ordering."""

    mapping: Dict[str, object] = {}
    mapping["tags"] = list(meta.tags)
    if meta.created is not None:
        mapping["created"] = meta.created
    if meta.modified is not None:
        mapping["modified"] = meta.modified
    if meta.role is not None:
        mapping["role"] = meta.role
    if meta.state is not None:
        mapping["state"] = meta.state
    if meta.thread is not None:
        mapping["thread"] = meta.thread
    if meta.projection_hints is not None:
        mapping["projection_hints"] = _canonical_projection_mapping(
            meta.projection_hints, _PROJECTION_HINT_KEYS
        )
    if meta.order is not None:
        if isinstance(meta.order, dict):
            mapping["order"] = _canonical_order_mapping(meta.order)
        else:
            mapping["order"] = meta.order
    if meta.lineage:
        lineage = _canonical_lineage_mapping(meta.lineage)
        if lineage:
            mapping["lineage"] = lineage
    return mapping


def _canonical_aux_mapping(raw: Dict[str, object]) -> Dict[str, object]:
    """Return a deterministically ordered copy of an auxiliary metadata dict."""

    canonical: Dict[str, object] = {}
    for key in sorted(raw):
        value = raw[key]
        if isinstance(value, dict):
            canonical[key] = _canonical_aux_mapping(value)
        else:
            canonical[key] = value
    return canonical


def _mapping_diff(
    before: Optional[Dict[str, object]], after: Optional[Dict[str, object]]
) -> Dict[str, object]:
    """Return a deterministic field-level diff between two mappings."""

    mapping_before = before or {}
    mapping_after = after or {}
    diff: Dict[str, object] = {}
    for key in sorted(set(mapping_before) | set(mapping_after)):
        value_before = mapping_before.get(key)
        value_after = mapping_after.get(key)
        if isinstance(value_before, dict) and isinstance(value_after, dict):
            nested = _mapping_diff(value_before, value_after)
            if nested:
                diff[key] = nested
        elif value_before != value_after:
            diff[key] = {"before": value_before, "after": value_after}
    return diff


def snapshot_with_identity(
    graph: BackboneGraph,
    *,
    include_identity: bool = True,
    epoch_header: Optional[Dict[str, object]] = None,
    canonical_version: str = CANONICAL_VERSION,
) -> Dict[str, object]:
    """Return a snapshot mapping with optional identity metadata attached."""

    snapshot_payload = snapshot_dict(graph)
    if not include_identity:
        return snapshot_payload

    snapshot_meta = snapshot_identity(snapshot_payload, canonical_version=canonical_version)
    identity: Dict[str, object] = {"snapshot": snapshot_meta}

    if epoch_header is not None:
        header = dict(epoch_header)
        epoch_meta = epoch_identity(header, canonical_version=canonical_version)
        identity["epoch"] = {**epoch_meta, "header": header}

    return {**snapshot_payload, "identity": identity}


def save_snapshot(
    graph: BackboneGraph,
    path: Path,
    *,
    include_identity: bool = True,
    epoch_header: Optional[Dict[str, object]] = None,
    canonical_version: str = CANONICAL_VERSION,
) -> None:
    """Serialize graph state to a deterministic JSON snapshot."""

    data = snapshot_with_identity(
        graph,
        include_identity=include_identity,
        epoch_header=epoch_header,
        canonical_version=canonical_version,
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def load_snapshot(path: Path) -> BackboneGraph:
    """Load a graph snapshot from JSON."""
    loaded = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise ValueError("snapshot must be a mapping")
    return load_snapshot_from_data(loaded)


def load_snapshot_from_data(loaded: Dict[str, object]) -> BackboneGraph:
    """Deserialize a snapshot from parsed JSON data."""
    graph = BackboneGraph()
    for node_id, mapping in _named_mappings(loaded.get("nodes"), "id"):
        graph.nodes[node_id] = _node_from_mapping(mapping)
    for edge_id, mapping in _named_mappings(loaded.get("edges"), "id"):
        graph.edges[edge_id] = _edge_from_mapping(mapping)
    return graph


def _named_mappings(raw: object | None, id_key: str) -> Iterable[Tuple[str, Dict[str, object]]]:
    """Yield (id, mapping) pairs from either a dict or a list of dicts."""
    if raw is None:
        return
    if isinstance(raw, dict):
        for entry_id, mapping in raw.items():
            if isinstance(entry_id, str) and isinstance(mapping, dict):
                yield entry_id, mapping
        return
    if isinstance(raw, list):
        for entry in raw:
            if not isinstance(entry, dict):
                continue
            entry_id = entry.get(id_key)
            if isinstance(entry_id, str):
                yield entry_id, entry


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
    common_nodes = sorted(set(nodes_a) & set(nodes_b))
    node_structure_changes: Dict[str, List[str]] = {}
    node_meta_changes: Dict[str, Dict[str, object]] = {}
    changed_nodes: List[str] = []
    for nid in common_nodes:
        before = nodes_a[nid]
        after = nodes_b[nid]
        structure_diff = [field for field in _NODE_STRUCTURE_FIELDS if before.get(field) != after.get(field)]
        meta_diff = _mapping_diff(before.get("meta"), after.get("meta"))
        if structure_diff or meta_diff:
            changed_nodes.append(nid)
            if structure_diff:
                node_structure_changes[nid] = structure_diff
            if meta_diff:
                node_meta_changes[nid] = meta_diff

    added_edges = sorted(set(edges_b) - set(edges_a))
    removed_edges = sorted(set(edges_a) - set(edges_b))
    common_edges = sorted(set(edges_a) & set(edges_b))
    edge_structure_changes: Dict[str, List[str]] = {}
    edge_meta_changes: Dict[str, Dict[str, object]] = {}
    changed_edges: List[str] = []
    for eid in common_edges:
        before = edges_a[eid]
        after = edges_b[eid]
        structure_diff = [field for field in _EDGE_STRUCTURE_FIELDS if before.get(field) != after.get(field)]
        projection_diff = _mapping_diff(before.get("projection"), after.get("projection"))
        meta_diff = _mapping_diff(before.get("meta"), after.get("meta"))
        meta_entry: Dict[str, object] = {}
        if projection_diff:
            meta_entry["projection"] = projection_diff
        if meta_diff:
            meta_entry["meta"] = meta_diff
        if structure_diff or meta_entry:
            changed_edges.append(eid)
            if structure_diff:
                edge_structure_changes[eid] = structure_diff
            if meta_entry:
                edge_meta_changes[eid] = meta_entry

    return {
        "added_nodes": added_nodes,
        "removed_nodes": removed_nodes,
        "changed_nodes": changed_nodes,
        "node_structure_changes": node_structure_changes,
        "node_meta_changes": node_meta_changes,
        "added_edges": added_edges,
        "removed_edges": removed_edges,
        "changed_edges": changed_edges,
        "edge_structure_changes": edge_structure_changes,
        "edge_meta_changes": edge_meta_changes,
    }


def _node_to_mapping(node: Node) -> Dict[str, object]:
    data: Dict[str, object] = {"type": node.type, "id": node.id}
    if node.name is not None:
        data["name"] = node.name
    data["semantic"] = {
        "inputs": [asdict(port) for port in node.semantic.inputs],
        "outputs": [asdict(port) for port in node.semantic.outputs],
        "edges": [asdict(edge) for edge in node.semantic.edges],
    }
    data["body"] = {
        "format": node.body.format,
        "content": node.body.content,
    }
    data["meta"] = _canonical_meta_mapping(node.meta)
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
    projection = getattr(edge, "projection", None)
    if projection:
        canonical = _canonical_projection_mapping(projection, _EDGE_PROJECTION_KEYS)
        if canonical:
            data["projection"] = canonical
    meta = getattr(edge, "meta", None)
    if meta:
        canonical_meta = _canonical_aux_mapping(meta)
        if canonical_meta:
            data["meta"] = canonical_meta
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


def snapshot_to_json(
    graph: BackboneGraph,
    *,
    include_identity: bool = True,
    epoch_header: Optional[Dict[str, object]] = None,
    canonical_version: str = CANONICAL_VERSION,
) -> str:
    """Return a prettified JSON representation of a snapshot."""

    data = snapshot_with_identity(
        graph,
        include_identity=include_identity,
        epoch_header=epoch_header,
        canonical_version=canonical_version,
    )
    return json.dumps(data, sort_keys=True, ensure_ascii=True, indent=2)


def _edge_from_mapping(mapping: Dict[str, object]) -> GraphEdge:
    return GraphEdge(
        id=str(mapping.get("id")),
        type=str(mapping.get("type")),
        from_id=str(mapping.get("from")),
        to_id=str(mapping.get("to")),
        role=str(mapping.get("role")) if mapping.get("role") is not None else None,
        projection=mapping.get("projection") if isinstance(mapping.get("projection"), dict) else None,
        meta=mapping.get("meta") if isinstance(mapping.get("meta"), dict) else None,
    )
