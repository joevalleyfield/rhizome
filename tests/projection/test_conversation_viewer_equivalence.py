from pathlib import Path

from rhizome.conversation.projection import project_transcript
from rhizome.event_log import EventLogEntry
from rhizome.graph import BackboneGraph, deterministic_edges, deterministic_nodes, reduce_events


FIXTURE = Path("tests/data/transcript/cliptools_sample.md")


def _sort_by_id(items):
    return sorted(items, key=lambda item: item[0])


def _projection_tuple(mapping):
    if not mapping:
        return ()
    return tuple(sorted(mapping.items()))


def _flatten_event_nodes(graph):
    return _sort_by_id(
        [
            (
                node.id,
                node.body.content,
                tuple(node.meta.tags),
            )
            for _, node in deterministic_nodes(graph)
        ]
    )


def _flatten_structural_nodes(bundle):
    return _sort_by_id(
        [
            (
                node["id"],
                node["body"]["content"],
                tuple(node["metadata"]["tags"]),
            )
            for node in bundle["nodes"]
        ]
    )


def _flatten_event_edges(graph):
    return _sort_by_id(
        [
            (
                edge.id,
                edge.from_id,
                edge.to_id,
                edge.type,
                edge.role,
                _projection_tuple(edge.projection),
            )
            for _, edge in deterministic_edges(graph)
        ]
    )


def _flatten_structural_edges(bundle):
    return _sort_by_id(
        [
            (
                edge["id"],
                edge["from"],
                edge["to"],
                edge["type"],
                edge.get("role"),
                _projection_tuple(edge.get("metadata", {}).get("projection")),
            )
            for edge in bundle["edges"]
        ]
    )


def test_conversation_structural_matches_event_graph():
    bundle = project_transcript(FIXTURE, mode="structural")
    events = project_transcript(FIXTURE, mode="events")
    graph = reduce_events(
        BackboneGraph(),
        [EventLogEntry.from_dict(evt) for evt in events],
    )

    assert _flatten_event_nodes(graph) == _flatten_structural_nodes(bundle)
    assert _flatten_event_edges(graph) == _flatten_structural_edges(bundle)
