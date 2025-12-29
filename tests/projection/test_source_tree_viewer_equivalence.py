from pathlib import Path

from rhizome.event_log import EventLogEntry
from rhizome.graph import BackboneGraph, deterministic_edges, deterministic_nodes, reduce_events
from rhizome.projection.source_tree import (
    _derive_structural_edges,
    _load_workspace,
    plan_source_tree_changes,
)


def _flatten_graph_nodes(graph: BackboneGraph):
    result = []
    for _, node in deterministic_nodes(graph):
        hints = node.meta.projection_hints or {}
        result.append(
            (
                node.id,
                node.name,
                node.body.format,
                node.body.content,
                tuple(sorted(node.meta.tags)),
                tuple(sorted(hints.items())),
            )
        )
    return sorted(result)


def _flatten_graph_edges(graph: BackboneGraph):
    result = []
    for _, edge in deterministic_edges(graph):
        projection = edge.projection or {}
        result.append(
            (
                edge.id,
                edge.from_id,
                edge.to_id,
                edge.type,
                edge.role,
                tuple(sorted(projection.items())),
            )
        )
    return sorted(result)


def _structural_workspace(nodes_dir: Path):
    workspace_result = _load_workspace(nodes_dir)
    planned = workspace_result.planned
    path_for_id = workspace_result.path_for_id
    edges = _derive_structural_edges(planned, path_for_id)
    nodes = []
    for node in planned.values():
        hints = node.node.meta.projection_hints or {}
        nodes.append(
            (
                node.node.id,
                node.node.name,
                node.node.body.format,
                node.node.body.content,
                tuple(sorted(node.node.meta.tags)),
                tuple(sorted(hints.items())),
            )
        )
    edge_list = []
    for edge in edges.values():
        projection = edge.projection or {}
        edge_list.append(
            (
                edge.id,
                edge.from_id,
                edge.to_id,
                edge.type,
                edge.role,
                tuple(sorted(projection.items())),
            )
        )
    return sorted(nodes), sorted(edge_list)


def test_source_tree_structural_matches_event_graph():
    nodes_dir = Path("tests/data/source_tree/simple/nodes")
    structural_nodes, structural_edges = _structural_workspace(nodes_dir)

    events = plan_source_tree_changes(
        nodes_dir,
        BackboneGraph(),
        timestamp="2025-01-01T00:00:00Z",
        actor="projection_test",
        context="projection_test",
    )
    entries = [EventLogEntry.from_dict(event) for event in events]
    graph = reduce_events(BackboneGraph(), entries)

    assert _flatten_graph_nodes(graph) == structural_nodes
    assert _flatten_graph_edges(graph) == structural_edges
