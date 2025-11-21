from pathlib import Path

import pytest

from rhizome.event_log import replay_events
from rhizome.graph import BackboneGraph, reduce_events


@pytest.mark.parametrize("log_path", ["tests/data/layout_annotation/graph_events.jsonl"])
def test_layout_annotation_edges_do_not_break_semantic_dag(log_path: str) -> None:
    graph = reduce_events(BackboneGraph(), replay_events(Path(log_path)))
    assert "note-1" in graph.nodes
    assert "target-1" in graph.nodes
    # Semantic edge note-1 -> target-1 is allowed; layout edges use a canvas placeholder
    assert graph.edges["edge-semantic"].type == "semantic"
    assert graph.edges["layout-1"].type == "layout"
    assert graph.edges["layout-2"].type == "layout"
