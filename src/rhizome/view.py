"""Text-first viewer for BackboneGraph, events, and bundles."""

from __future__ import annotations

from typing import Iterable, List, Sequence

from .bundles import Bundle
from .event_log import EventLogEntry
from .graph import BackboneGraph


def view_graph(graph: BackboneGraph) -> str:
    """Render a deterministic text view of the graph."""
    lines: List[str] = []
    node_items = sorted(graph.nodes.items())
    edge_items = sorted(graph.edges.items())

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
    for node_id, node in sorted(graph.nodes.items()):
        label = node.name or node_id
        lines.append(f'  "{node_id}" [label="{label}\\n({node.type})"];')
    for edge_id, edge in sorted(graph.edges.items()):
        label = edge.role or edge.type
        lines.append(f'  "{edge.from_id}" -> "{edge.to_id}" [label="{label}"];')
    lines.append("}")
    return "\n".join(lines)


def view_events(events: Iterable[EventLogEntry]) -> str:
    """Render a deterministic text view of events."""
    items = sorted(list(events), key=lambda e: (e.ts, e.id))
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
