from pathlib import Path

from rhizome.event_log import EventLogEntry, replay_events
from rhizome.graph import BackboneGraph, reduce_events

from rhizome.tools.notebook_bridge import _load_session, session_to_events
from rhizome_tui.projection import (
    ConversationProjection,
    NodeListProjection,
    NotebookProjection,
    projection_registry,
    render_detail,
    render_tree,
)


def _load_graph_from_fixture(path: Path) -> BackboneGraph:
    events = replay_events(path)
    return reduce_events(BackboneGraph(), events)


def test_render_tree_orders_anchor_nodes_with_attachments() -> None:
    graph = _load_graph_from_fixture(Path("tests/viewer/annotations/events.jsonl"))
    tree = render_tree(graph)

    assert len(tree.roots) == 2
    first = tree.roots[0]
    second = tree.roots[1]

    assert first.label.startswith("🔸 target-alpha — Definition: Target Alpha")
    assert "annotations:3" in first.label
    assert second.label.startswith("🔸 target-beta — Definition: Target Beta")
    assert "annotations:1" in second.label
    assert len(first.children) == 3
    assert len(second.children) == 1
    assert not any(root.entry_id == "group:orphans" for root in tree.roots)


def test_render_detail_includes_projection_hints_and_body() -> None:
    graph = _load_graph_from_fixture(Path("tests/viewer/annotations/events.jsonl"))
    detail = render_detail("ann-alpha-0", graph)

    assert "Alpha leading" in detail
    assert "projection hints:" in detail
    assert "body format: markdown" in detail
    assert "body preview:" in detail
    assert "incoming semantic edges:" in detail
    assert "outgoing semantic edges:" in detail
    assert "annotations:" in detail
    assert "anchor context:" in detail
    assert "semantic children" in detail
    assert "semantic parents" in detail
    assert "warnings:" in detail
    assert "(none)" in detail


def test_projection_registry_names_include_all_views() -> None:
    expected = ["identity", "node_list", "conversation", "notebook"]
    assert projection_registry.names() == expected
    assert projection_registry.default_name() == "identity"
    assert projection_registry.get("conversation").name == "conversation"
    assert projection_registry.next_projection("conversation") == "notebook"
    assert projection_registry.next_projection("notebook") == "identity"
    assert projection_registry.next_projection("unknown") == "identity"


def test_conversation_projection_groups_messages() -> None:
    graph = _load_graph_from_fixture(Path("tests/data/conversation/valid_events.jsonl"))
    projection = ConversationProjection()
    tree = projection.render_tree(graph)

    assert len(tree.roots) == 1
    root = tree.roots[0]
    assert root.label == "Conversation"
    assert len(root.children) == len(graph.nodes)
    assert root.children[0].label.startswith("User")


def _load_notebook_graph() -> BackboneGraph:
    session = _load_session(Path("tests/data/notebook/roundtrip.json"), None)
    events = [EventLogEntry.from_dict(event) for event in session_to_events(session)]
    return reduce_events(BackboneGraph(), events)


def test_notebook_projection_groups_cells_under_container() -> None:
    graph = _load_notebook_graph()
    projection = NotebookProjection()
    tree = projection.render_tree(graph)

    assert len(tree.roots) == 1
    root = tree.roots[0]
    assert root.label.startswith("Notebook:")
    assert len(root.children) == 2
    assert "markdown" in root.children[0].label
    assert "code" in root.children[1].label


def test_node_list_projection_orders_nodes_alphabetically() -> None:
    graph = _load_graph_from_fixture(Path("tests/viewer/annotations/events.jsonl"))
    projection = NodeListProjection()
    tree = projection.render_tree(graph)

    assert len(tree.roots) == len(graph.nodes)
    assert tree.roots[0].label.startswith("Annotation: Alpha follow-up")
    assert tree.roots[-1].label.startswith("Definition: Target Beta")
