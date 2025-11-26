"""Text-first viewer for BackboneGraph, events, and bundles."""

from __future__ import annotations

import json
from dataclasses import asdict
from typing import Dict, Iterable, List, Sequence, Tuple

from .bundles import Bundle
from .event_log import EventLogEntry
from .graph import BackboneGraph


def _sorted_nodes(graph: BackboneGraph) -> List[Tuple[str, object]]:
    return sorted(graph.nodes.items())


def _sorted_edges(graph: BackboneGraph) -> List[Tuple[str, object]]:
    return sorted(graph.edges.items())


def _sorted_events(events: Iterable[EventLogEntry]) -> List[EventLogEntry]:
    return sorted(list(events), key=lambda e: (e.ts, e.id))


def view_graph(graph: BackboneGraph) -> str:
    """Render a deterministic text view of the graph."""
    lines: List[str] = []
    node_items = _sorted_nodes(graph)
    edge_items = _sorted_edges(graph)

    lines.append(f"Nodes ({len(node_items)}):")
    for node_id, node in node_items:
        name_part = f" name={node.name}" if node.name else ""
        lines.append(f"- {node_id} [{node.type}]{name_part}")

    lines.append(f"Edges ({len(edge_items)}):")
    for edge_id, edge in edge_items:
        role_part = f" role={edge.role}" if edge.role else ""
        lines.append(f"- {edge_id}: {edge.from_id} -> {edge.to_id} [{edge.type}]{role_part}")

    return "\n".join(lines)


def view_graph_dot(graph: BackboneGraph) -> str:
    """Render a DOT representation of the graph."""
    lines: List[str] = ["digraph rhizome {", '  rankdir="LR";']
    for node_id, node in _sorted_nodes(graph):
        label = node.name or node_id
        lines.append(f'  "{node_id}" [label="{label}\\n({node.type})"];')
    for edge_id, edge in _sorted_edges(graph):
        label = edge.role or edge.type
        lines.append(f'  "{edge.from_id}" -> "{edge.to_id}" [label="{label}"];')
    lines.append("}")
    return "\n".join(lines)


def view_events(events: Iterable[EventLogEntry]) -> str:
    """Render a deterministic text view of events."""
    items = _sorted_events(events)
    lines: List[str] = [f"Events ({len(items)}):"]
    for event in items:
        actor_part = f" actor={event.actor}" if event.actor else ""
        context_part = f" context={event.context}" if event.context else ""
        lines.append(f"- {event.ts} {event.type} id={event.id}{actor_part}{context_part}")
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
    nodes = [asdict(node) for _, node in _sorted_nodes(graph)]
    edges = [asdict(edge) for _, edge in _sorted_edges(graph)]
    return {"nodes": nodes, "edges": edges}


def events_to_list(events: Iterable[EventLogEntry]) -> List[Dict[str, object]]:
    """Return deterministic list of event dictionaries."""
    return [event.to_dict() for event in _sorted_events(events)]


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
