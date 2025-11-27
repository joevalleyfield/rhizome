from pathlib import Path

from rhizome.bundles import load_bundle
from rhizome.event_log import EventLogEntry, replay_events
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.view import subgraph_for_ids, view_bundle, view_events


def test_view_events_outputs_deterministic_summary() -> None:
    log_path = Path("tests/data/events/simple_flow.jsonl")
    events = list(replay_events(log_path))
    output = view_events(events)
    assert output.startswith("Events (5):")
    assert "node_created" in output
    assert "edge_created" in output


def test_view_events_includes_metadata_when_present() -> None:
    events = [
        EventLogEntry(
            id="evt-1",
            ts="2025-01-01T00:00:00Z",
            type="node_created",
            actor="tester",
            context="session:test",
            metadata={
                "projection": {"origin": "markdown", "path": "README.md", "anchor": "h1"},
                "domain": "shell",
                "continuation": "cont-1",
            },
            payload={"node": {"id": "n1"}},
        )
    ]
    output = view_events(events)
    assert "metadata" in output
    assert "markdown" in output
    assert "shell" in output


def test_view_bundle_summaries_contents() -> None:
    bundle = load_bundle(Path("tests/data/bundles/simple_flow_subset.yaml"))
    output = view_bundle(bundle)
    assert "bundle-simple-flow" in output
    assert "Nodes (2):" in output
    assert "Edges (1):" in output
    assert "description: subset of simple flow covering story and sequence link" in output


def test_subgraph_for_ids_filters_graph() -> None:
    log_path = Path("tests/data/events/simple_flow.jsonl")
    graph = reduce_events(BackboneGraph(), replay_events(log_path))
    bundle = load_bundle(Path("tests/data/bundles/simple_flow_subset.yaml"))
    subset = subgraph_for_ids(graph, bundle.nodes, bundle.edges)
    assert set(subset.nodes) == set(bundle.nodes)
    assert set(subset.edges) == set(bundle.edges)
