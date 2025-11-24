from __future__ import annotations

from pathlib import Path

from rhizome.bundles import bundle_to_event_sublog, load_bundle
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.event_log import replay_events
from rhizome.view import view_graph, view_graph_dot


def test_bundle_sublog_replay_and_view() -> None:
    log_path = Path("tests/data/events/simple_flow.jsonl")
    bundle_path = Path("tests/data/bundles/simple_flow_subset.yaml")

    bundle = load_bundle(bundle_path)
    sublog = bundle_to_event_sublog(bundle, log_path)

    # Hash chain should be recomputed and contiguous.
    assert sublog
    assert sublog[0].prev is None
    for prev, curr in zip(sublog, sublog[1:]):
        assert curr.prev == prev.hash

    # Replay sublog and ensure it contains only the bundle nodes/edges.
    graph = reduce_events(BackboneGraph(), sublog)
    assert set(graph.nodes.keys()) == set(bundle.nodes)
    assert set(graph.edges.keys()) == set(bundle.edges)

    # Viewing should mention the selected nodes in both text and DOT outputs.
    text_view = view_graph(graph)
    dot_view = view_graph_dot(graph)
    for node_id in bundle.nodes:
        assert node_id in text_view
        assert node_id in dot_view

    # Optional: compare to stored snapshots for casual inspection stability.
    snapshots_dir = Path("tests/data/bundles")
    assert (snapshots_dir / "simple_flow_subset.txt").read_text(encoding="utf-8") == text_view
    assert (snapshots_dir / "simple_flow_subset.dot").read_text(encoding="utf-8") == dot_view
