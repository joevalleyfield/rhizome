from pathlib import Path

from rhizome.bundles import Bundle, bundle_from_graph, bundle_to_event_sublog, load_bundle
from rhizome.event_log import replay_events
from rhizome.graph import BackboneGraph, reduce_events
from tests.flow_constants import FLOW_NODE_IDS


def _graph_from_fixture() -> BackboneGraph:
    log_path = Path("tests/data/events/simple_flow.jsonl")
    return reduce_events(BackboneGraph(), replay_events(log_path))


def test_load_bundle_round_trip(tmp_path: Path) -> None:
    bundle_yaml = tmp_path / "bundle.yaml"
    bundle_yaml.write_text(
        "\n".join(
            [
                "id: bundle-1",
                "name: Example Bundle",
                "nodes: [a, b]",
                "edges: [e1]",
                "events: [ev-1]",
                "metadata:",
                "  description: demo",
            ]
        ),
        encoding="utf-8",
    )
    bundle = load_bundle(bundle_yaml)
    assert bundle.id == "bundle-1"
    assert bundle.name == "Example Bundle"
    assert bundle.nodes == ["a", "b"]
    assert bundle.edges == ["e1"]
    assert bundle.events == ["ev-1"]
    assert bundle.metadata.get("description") == "demo"


def test_bundle_from_graph_selects_nodes_and_edges() -> None:
    graph = _graph_from_fixture()
    # Select only the sequence + story nodes so we pick up the first edge.
    bundle = bundle_from_graph(
        graph, selector=lambda n: n.id in {FLOW_NODE_IDS["sequence"], FLOW_NODE_IDS["story"]}, bundle_id="b1"
    )
    assert set(bundle.nodes) == {FLOW_NODE_IDS["sequence"], FLOW_NODE_IDS["story"]}
    assert set(bundle.edges) == {"edge-first"}


def test_bundle_to_event_sublog_filters_and_rehashes(tmp_path: Path) -> None:
    log_path = Path("tests/data/events/simple_flow.jsonl")
    # Build a bundle capturing two nodes and the connecting edge.
    bundle = Bundle(
        id="bundle-sublog",
        name=None,
        nodes=[FLOW_NODE_IDS["sequence"], FLOW_NODE_IDS["story"]],
        edges=["edge-first"],
        events=[],
    )

    sublog = bundle_to_event_sublog(bundle, log_path)
    # Should include two node_created and one edge_created.
    assert [e.type for e in sublog] == ["node_created", "node_created", "edge_created"]
    # Hash chain should be contiguous.
    prev = None
    for entry in sublog:
        assert entry.prev == prev
        prev = entry.hash
