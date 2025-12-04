from pathlib import Path

from rhizome.event_log import replay_events
from rhizome.graph import BackboneGraph, reduce_events

from rhizome_tui.projection import render_detail, render_tree


def _load_graph_from_fixture(path: Path) -> BackboneGraph:
    events = replay_events(path)
    return reduce_events(BackboneGraph(), events)


def test_render_tree_orders_anchor_nodes_with_attachments() -> None:
    graph = _load_graph_from_fixture(Path("tests/viewer/annotations/events.jsonl"))
    tree = render_tree(graph)

    assert len(tree.roots) == 2
    first = tree.roots[0]
    second = tree.roots[1]

    assert first.label.endswith("Target Alpha [definition]")
    assert second.label.endswith("Target Beta [definition]")
    assert len(first.children) == 3
    assert len(second.children) == 1
    assert not any(root.entry_id == "group:orphans" for root in tree.roots)


def test_render_detail_includes_projection_hints_and_body() -> None:
    graph = _load_graph_from_fixture(Path("tests/viewer/annotations/events.jsonl"))
    detail = render_detail("ann-alpha-0", graph)

    assert "Alpha leading" in detail
    assert "projection hints:" in detail
    assert "body format: markdown" in detail
