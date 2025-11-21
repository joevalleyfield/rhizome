"""Text-first viewer for BackboneGraph and snapshots."""

from __future__ import annotations

from typing import Iterable, List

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
