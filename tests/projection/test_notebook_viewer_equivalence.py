from pathlib import Path
import uuid

from rhizome.event_log import EventLogEntry
from rhizome.graph import BackboneGraph, deterministic_edges, deterministic_nodes, reduce_events
from rhizome.notebook.bridge import _cell_node, _session_namespace, session_to_events
from rhizome.tools.notebook_bridge import _load_session


def _flatten_graph_nodes(graph: BackboneGraph):
    result = []
    for _, node in deterministic_nodes(graph):
        hints = node.meta.projection_hints or {}
        result.append(
            (
                node.id,
                node.body.format,
                node.body.content,
                tuple(node.meta.tags),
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


def _structural_notebook_nodes(session, ts: str):
    nodes = []
    for idx, cell in enumerate(session.cells):
        node = _cell_node(cell, session, idx, ts)
        projection_hints = node["meta"].get("projection_hints") or {}
        nodes.append(
            (
                node["id"],
                node["body"]["format"],
                node["body"]["content"],
                tuple(node["meta"]["tags"]),
                tuple(sorted(projection_hints.items())),
            )
        )
    return sorted(nodes)


def _structural_notebook_edges(session, ts: str):
    edges = []
    session_ns = _session_namespace(session.id)
    previous = None
    for cell in session.cells:
        if previous is not None:
            edge_id = str(uuid.uuid5(session_ns, f"edge:{previous.id}:{cell.id}"))
            edges.append(
                (
                    edge_id,
                    previous.id,
                    cell.id,
                    "annotation",
                    "next",
                    tuple(),
                )
            )
        previous = cell
    return sorted(edges)


def test_notebook_structural_matches_event_graph():
    session = _load_session(Path("tests/data/notebook/roundtrip.json"), None)
    events = session_to_events(session)
    entries = [EventLogEntry.from_dict(event) for event in events]
    graph = reduce_events(BackboneGraph(), entries)

    ts = events[0]["ts"]
    assert ts

    assert _flatten_graph_nodes(graph) == _structural_notebook_nodes(session, ts)
    assert _flatten_graph_edges(graph) == _structural_notebook_edges(session, ts)
