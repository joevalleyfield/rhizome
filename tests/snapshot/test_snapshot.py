from pathlib import Path

from rhizome.event_log import replay_events
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.snapshot import load_snapshot, save_snapshot
from rhizome.view import view_graph
from tests.flow_constants import FLOW_NODE_IDS


def test_snapshot_round_trip(tmp_path: Path) -> None:
    log_path = Path("tests/data/events/simple_flow.jsonl")
    graph = reduce_events(BackboneGraph(), replay_events(log_path))

    snapshot_path = tmp_path / "snapshot.json"
    save_snapshot(graph, snapshot_path)

    loaded = load_snapshot(snapshot_path)
    assert set(loaded.nodes.keys()) == set(FLOW_NODE_IDS.values())
    assert set(loaded.edges.keys()) == {"edge-first", "edge-second"}


def test_view_graph_output(tmp_path: Path) -> None:
    log_path = Path("tests/data/events/simple_flow.jsonl")
    graph = reduce_events(BackboneGraph(), replay_events(log_path))

    output = view_graph(graph)
    assert "Nodes (3):" in output
    assert "Edges (2):" in output
    for nid in FLOW_NODE_IDS.values():
        assert nid in output
    for eid in ("edge-first", "edge-second"):
        assert eid in output
