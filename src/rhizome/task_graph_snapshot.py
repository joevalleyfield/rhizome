"""Helpers that convert task graph projection snapshots into BackboneGraph state."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Iterable

from rhizome.graph import BackboneGraph, GraphEdge
from rhizome.nodes import BodySection, MetaSection, Node, SemanticSection
from rhizome.snapshot import load_snapshot_from_data

_TASK_GRAPH_KIND_TO_NODE_TYPE: Dict[str, str] = {
    "template": "definition",
    "capability": "annotation",
    "instance": "instance",
}


def _task_graph_node_type(kind: str | None) -> str:
    return _TASK_GRAPH_KIND_TO_NODE_TYPE.get(kind, "definition")


def _build_task_graph_node(entry: Dict[str, object]) -> Node:
    node_id = entry.get("id")
    if not isinstance(node_id, str):
        raise ValueError("task graph node missing id")
    kind = entry.get("kind")
    summary = entry.get("summary")
    template_summary = entry.get("template_summary")
    if isinstance(template_summary, dict):
        content: object = {"kind": kind, "summary": summary, "template_summary": template_summary}
    else:
        content = {"kind": kind, "summary": summary, "node": entry}
    return Node(
        type=_task_graph_node_type(kind if isinstance(kind, str) else None),
        id=node_id,
        name=summary if isinstance(summary, str) else None,
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="task_graph", content=content),
        meta=MetaSection(
            tags=[kind if isinstance(kind, str) else "task_graph"],
            created=None,
            modified=None,
            role=None,
            state=None,
            thread=None,
            projection_hints=None,
            order=None,
            lineage=None,
        ),
    )


def load_graph_from_task_projection(payload: Dict[str, object]) -> BackboneGraph:
    """Convert a task_graph projection payload into a BackboneGraph."""

    nodes_raw = payload.get("nodes")
    edges_raw = payload.get("edges")
    if not isinstance(nodes_raw, list) or not isinstance(edges_raw, list):
        raise ValueError("task graph projection payload missing nodes/edges")
    graph = BackboneGraph()
    for node_entry in nodes_raw:
        if not isinstance(node_entry, dict):
            continue
        graph.add_node(_build_task_graph_node(node_entry))
    schema_version = payload.get("schema_version")
    projection_source = schema_version if isinstance(schema_version, str) and schema_version else "task_graph"
    projection_template = {"source": projection_source, "origin": "task_graph"}
    for edge_entry in edges_raw:
        if not isinstance(edge_entry, dict):
            continue
        edge_id = edge_entry.get("id")
        edge_type = edge_entry.get("type")
        from_id = edge_entry.get("from")
        to_id = edge_entry.get("to")
        if not all(isinstance(value, str) for value in (edge_id, edge_type, from_id, to_id)):
            continue
        if from_id not in graph.nodes or to_id not in graph.nodes:
            continue
        if edge_id in graph.edges:
            continue
        role = edge_entry.get("description") if isinstance(edge_entry.get("description"), str) else None
        graph.add_edge(
            GraphEdge(
                id=edge_id,
                type=edge_type,
                from_id=from_id,
                to_id=to_id,
                role=role,
                projection=dict(projection_template),
            )
        )
    return graph


def load_graph_from_snapshot_path(snapshot_path: Path) -> BackboneGraph:
    """Deserialize a snapshot JSON file into a BackboneGraph."""

    raw = json.loads(snapshot_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("snapshot must be a JSON mapping")
    schema_version = raw.get("schema_version")
    if isinstance(schema_version, str) and schema_version.startswith("task_graph"):
        return load_graph_from_task_projection(raw)
    return load_snapshot_from_data(raw)
