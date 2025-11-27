"""Text-first viewer for BackboneGraph, events, and bundles."""

from __future__ import annotations

import json
from dataclasses import asdict
from typing import Dict, Iterable, List, Optional, Sequence

from .bundles import Bundle
from .event_log import EventLogEntry, deterministic_events
from .graph import BackboneGraph, deterministic_edges, deterministic_nodes
from .nodes import Node


def view_graph(graph: BackboneGraph, show_cell_outputs: bool = False) -> str:
    """Render a deterministic text view of the graph."""
    lines: List[str] = []
    node_items = deterministic_nodes(graph)
    edge_items = deterministic_edges(graph)

    lines.append(f"Nodes ({len(node_items)}):")
    for node_id, node in node_items:
        name_part = f" name={node.name}" if node.name else ""
        lines.append(f"- {node_id} [{node.type}]{name_part}")
        lines.extend(_format_cell_details(node, show_cell_outputs))

    lines.append(f"Edges ({len(edge_items)}):")
    for edge_id, edge in edge_items:
        role_part = f" role={edge.role}" if edge.role else ""
        lines.append(f"- {edge_id}: {edge.from_id} -> {edge.to_id} [{edge.type}]{role_part}")

    return "\n".join(lines)


def view_graph_dot(graph: BackboneGraph) -> str:
    """Render a DOT representation of the graph."""
    lines: List[str] = ["digraph rhizome {", '  rankdir="LR";']
    has_cells = any(node.body.format == "cell" for _, node in deterministic_nodes(graph))
    for node_id, node in deterministic_nodes(graph):
        attrs = _dot_attrs_for_node(node_id, node)
        lines.append(f'  "{node_id}" [{attrs}];')
    for edge_id, edge in deterministic_edges(graph):
        label = edge.role or edge.type
        lines.append(f'  "{edge.from_id}" -> "{edge.to_id}" [label="{label}"];')
    if has_cells:
        lines.append('  subgraph cluster_legend {')
        lines.append('    label="Legend"; style="dashed";')
        lines.append('    "cell_legend" [label="cell node" shape="box" style="rounded"];')
        lines.append("  }")
    lines.append("}")
    return "\n".join(lines)


def view_events(events: Iterable[EventLogEntry]) -> str:
    """Render a deterministic text view of events."""
    items = deterministic_events(events)
    lines: List[str] = [f"Events ({len(items)}):"]
    for event in items:
        actor_part = f" actor={event.actor}" if event.actor else ""
        context_part = f" context={event.context}" if event.context else ""
        metadata_part = ""
        if event.metadata:
            metadata_part = f" metadata={json.dumps(event.metadata, sort_keys=True, ensure_ascii=False)}"
        lines.append(f"- {event.ts} {event.type} id={event.id}{actor_part}{context_part}{metadata_part}")
    return "\n".join(lines)


def view_bundle(bundle: Bundle) -> str:
    """Render a deterministic text summary of a bundle."""
    name_part = f" name={bundle.name}" if bundle.name else ""
    lines: List[str] = [f"Bundle {bundle.id}{name_part}"]
    lines.append(f"Nodes ({len(bundle.nodes)}):")
    for node_id in sorted(bundle.nodes):
        lines.append(f"- {node_id}")
    lines.append(f"Edges ({len(bundle.edges)}):")
    for edge_id in sorted(bundle.edges):
        lines.append(f"- {edge_id}")
    lines.append(f"Events ({len(bundle.events)}):")
    for event_id in sorted(bundle.events):
        lines.append(f"- {event_id}")
    if bundle.metadata:
        lines.append("Metadata:")
        for key, value in sorted(bundle.metadata.items()):
            lines.append(f"- {key}: {value}")
    return "\n".join(lines)


def graph_to_dict(graph: BackboneGraph) -> Dict[str, object]:
    """Return a deterministic dict representation of a graph."""
    def _normalized_order(order: Optional[Dict[str, object]]) -> Optional[Dict[str, object]]:
        if order is None:
            return None
        position = order.get("position")
        key = order.get("key")
        cleaned: Dict[str, object] = {}
        if position is not None:
            cleaned["position"] = position
        if key is not None:
            cleaned["key"] = key
        return cleaned if cleaned else None

    nodes = []
    for _, node in deterministic_nodes(graph):
        meta = {
            "tags": list(node.meta.tags),
            "created": node.meta.created,
            "modified": node.meta.modified,
            "order": _normalized_order(node.meta.order),
        }
        # Include newer metadata only when present to avoid noisy None fields.
        if node.meta.role is not None:
            meta["role"] = node.meta.role
        if node.meta.state is not None:
            meta["state"] = node.meta.state
        if node.meta.thread is not None:
            meta["thread"] = node.meta.thread
        if node.meta.projection_hints:
            meta["projection_hints"] = node.meta.projection_hints
        if node.meta.lineage:
            meta["lineage"] = node.meta.lineage

        nodes.append(
            {
                "type": node.type,
                "id": node.id,
                **({"name": node.name} if node.name is not None else {}),
                "semantic": asdict(node.semantic),
                "body": {"format": node.body.format, "content": node.body.content},
                "meta": meta,
            }
        )

    edges = [asdict(edge) for _, edge in deterministic_edges(graph)]
    return {"nodes": nodes, "edges": edges}


def events_to_list(events: Iterable[EventLogEntry]) -> List[Dict[str, object]]:
    """Return deterministic list of event dictionaries."""
    return [event.to_dict() for event in deterministic_events(events)]


def bundle_to_dict(bundle: Bundle) -> Dict[str, object]:
    """Return a deterministic dict representation of a bundle."""
    return {
        "id": bundle.id,
        "name": bundle.name,
        "nodes": sorted(bundle.nodes),
        "edges": sorted(bundle.edges),
        "events": sorted(bundle.events),
        "metadata": dict(sorted(bundle.metadata.items())),
    }


def graph_to_json(graph: BackboneGraph) -> str:
    return json.dumps(graph_to_dict(graph), sort_keys=True, ensure_ascii=False)


def events_to_json(events: Iterable[EventLogEntry]) -> str:
    return json.dumps(events_to_list(events), sort_keys=True, ensure_ascii=False)


def bundle_to_json(bundle: Bundle) -> str:
    return json.dumps(bundle_to_dict(bundle), sort_keys=True, ensure_ascii=False)


def subgraph_for_ids(graph: BackboneGraph, node_ids: Sequence[str], edge_ids: Sequence[str]) -> BackboneGraph:
    """Create a BackboneGraph containing only the specified nodes/edges."""
    subset = BackboneGraph()
    for node_id in node_ids:
        if node_id in graph.nodes:
            subset.nodes[node_id] = graph.nodes[node_id]
    for edge_id in edge_ids:
        edge = graph.edges.get(edge_id)
        if edge and edge.from_id in subset.nodes and edge.to_id in subset.nodes:
            subset.edges[edge_id] = edge
    return subset


def _dot_attrs_for_node(node_id: str, node: Node) -> str:
    """Return DOT attributes for a node, with special casing for cells."""

    if node.body.format == "cell" and isinstance(node.body.content, dict):
        cell = node.body.content.get("cell")
        if isinstance(cell, dict):
            cell_type = cell.get("cell_type") or "cell"
            language = cell.get("language")
            label_parts = [node_id, f"({cell_type})"]
            if isinstance(language, str) and language:
                label_parts.append(f"[{language}]")
            label = "\\n".join(label_parts)
            return f'label="{label}" shape="box" style="rounded"'

    label = node.name or node_id
    return f'label="{label}\\n({node.type})"'


def _format_cell_details(node: Node, show_outputs: bool) -> List[str]:
    """Render indented cell details for text view when present."""

    if node.body.format != "cell":
        return []
    content = node.body.content
    if not isinstance(content, dict):
        return []
    cell = content.get("cell")
    if not isinstance(cell, dict):
        return []

    lines: List[str] = []
    language = cell.get("language")
    if isinstance(language, str) and language:
        lines.append(f"  language={language}")
    source = cell.get("source")
    if isinstance(source, str) and source:
        first_line = source.splitlines()[0]
        lines.append(f"  source: {first_line}")
    outputs = cell.get("outputs")
    if isinstance(outputs, list):
        lines.append(f"  outputs={len(outputs)}")
        if show_outputs and outputs:
            for idx, output in enumerate(outputs):
                lines.append(f"    output[{idx}]: {output.get('type')}")
    return lines
