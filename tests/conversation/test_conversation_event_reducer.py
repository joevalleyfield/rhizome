from pathlib import Path

import pytest

from rhizome.conversation.projection import project_transcript
from rhizome.event_log import EventLogEntry, replay_events
from rhizome.graph import (
    BackboneGraph,
    deterministic_edges,
    deterministic_nodes,
    reduce_events,
)


FIXTURE = Path("tests/data/transcript/cliptools_sample.md")


def _structural_bundle() -> tuple[dict[str, dict], dict[str, dict]]:
    bundle = project_transcript(FIXTURE, mode="structural")
    nodes = {node["id"]: node for node in bundle["nodes"]}
    edges = {edge["id"]: edge for edge in bundle["edges"]}
    return nodes, edges


def _build_graph_from_events(events: list[dict[str, object]]) -> BackboneGraph:
    graph = reduce_events(
        BackboneGraph(),
        [EventLogEntry.from_dict(event) for event in events],
    )
    return graph


def test_append_message_reducer_builds_structural_graph() -> None:
    events = project_transcript(FIXTURE, mode="events")
    graph = _build_graph_from_events(events)

    nodes = {node.id: node for _, node in deterministic_nodes(graph)}
    edges = {edge.id: edge for _, edge in deterministic_edges(graph)}
    expected_nodes, expected_edges = _structural_bundle()

    assert nodes.keys() == expected_nodes.keys()
    assert edges.keys() == expected_edges.keys()

    first_node = next(iter(nodes.values()))
    expected_first = expected_nodes[first_node.id]
    assert first_node.body.content == expected_first["body"]["content"]
    assert first_node.meta.tags == expected_first["metadata"]["tags"]
    assert first_node.meta.projection_hints is None

    first_edge = next(iter(edges.values()))
    expected_edge = expected_edges[first_edge.id]
    assert first_edge.from_id == expected_edge["from"]
    assert first_edge.to_id == expected_edge["to"]
    assert first_edge.type == expected_edge["type"]
    assert first_edge.projection == expected_edge["metadata"]["projection"]


def test_append_message_requires_sequential_projection_order() -> None:
    events = project_transcript(FIXTURE, mode="events")
    # Intentionally skip an order value to trigger validation.
    events[1]["metadata"]["projection"]["projection_order"] = 42

    with pytest.raises(ValueError):
        _build_graph_from_events(events)


def test_event_log_fixture_replays_conversation_graph() -> None:
    fixture_path = Path("tests/data/conversation/valid_events.jsonl")
    events = list(replay_events(fixture_path))
    graph = reduce_events(BackboneGraph(), events)

    nodes = {node.id: node for _, node in deterministic_nodes(graph)}
    edges = {edge.id: edge for _, edge in deterministic_edges(graph)}
    expected_nodes, expected_edges = _structural_bundle()

    assert nodes.keys() == expected_nodes.keys()
    assert edges.keys() == expected_edges.keys()
