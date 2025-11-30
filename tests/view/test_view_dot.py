from pathlib import Path

from rhizome.event_log import replay_events
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.view import view_graph_dot
from tests.flow_constants import FLOW_NODE_IDS


def test_view_graph_dot_outputs_edges_and_nodes() -> None:
    log_path = Path("tests/data/events/simple_flow.jsonl")
    graph = reduce_events(BackboneGraph(), replay_events(log_path))
    dot = view_graph_dot(graph)
    assert FLOW_NODE_IDS["story"] in dot
    assert FLOW_NODE_IDS["compute"] in dot
    assert 'edge-first' not in dot  # edges are represented as arrows, not ids
    assert f'"{FLOW_NODE_IDS["sequence"]}" -> "{FLOW_NODE_IDS["story"]}"' in dot
