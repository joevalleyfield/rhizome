from pathlib import Path
from typing import Dict, Optional

from rhizome.event_log import EventLogEntry, replay_events
from rhizome.graph import BackboneGraph, GraphEdge, reduce_events
from rhizome.nodes import BodySection, MetaSection, Node, SemanticSection

from rhizome.tools.notebook_bridge import _load_session, session_to_events
from rhizome_tui.projection import (
    ConversationProjection,
    NodeListProjection,
    NotebookProjection,
    ProjectionRegistry,
    TaskTemplateProjection,
    TreeModel,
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
    expected = ["identity", "node_list", "conversation", "notebook", "task_graph", "task_templates"]
    assert projection_registry.names() == expected
    assert projection_registry.default_name() == "identity"
    assert projection_registry.get("conversation").name == "conversation"
    assert projection_registry.next_projection("conversation") == "notebook"
    assert projection_registry.next_projection("notebook") == "task_graph"
    assert projection_registry.next_projection("task_graph") == "task_templates"
    assert projection_registry.next_projection("task_templates") == "identity"
    assert projection_registry.next_projection("unknown") == "identity"


def test_projection_registry_registers_with_groups() -> None:
    class DemoProjection:
        name = "demo"
        label = "Demo Lens"
        group = "Extras"

        def render_tree(self, graph: BackboneGraph) -> TreeModel:
            return TreeModel(roots=[])

        def render_detail(self, node_id: str, graph: BackboneGraph) -> str:
            return f"demo detail for {node_id}"

        def filters(self, graph: BackboneGraph):
            return None

    registry = ProjectionRegistry([NodeListProjection])
    registry.register(DemoProjection, after="node_list")

    assert registry.names() == ["node_list", "demo"]
    descriptors = registry.descriptors()
    assert descriptors == [
        {"name": "node_list", "label": "Node list", "group": "Core"},
        {"name": "demo", "label": "Demo Lens", "group": "Extras"},
    ]
    assert registry.next_projection("node_list") == "demo"
    assert isinstance(registry.get("demo"), DemoProjection)


def test_conversation_projection_groups_messages() -> None:
    graph = _load_graph_from_fixture(Path("tests/data/conversation/valid_events.jsonl"))
    projection = ConversationProjection()
    tree = projection.render_tree(graph)

    assert len(tree.roots) == 1
    root = tree.roots[0]
    assert root.label == "Conversation"
    assert len(root.children) == len(graph.nodes)
    assert root.children[0].label.startswith("User")


def test_conversation_detail_highlights_context() -> None:
    graph = _load_graph_from_fixture(Path("tests/data/conversation/valid_events.jsonl"))
    projection = ConversationProjection()
    detail = projection.render_detail("1b03f00f-314c-5aae-a921-a9c833c3e07e", graph)
    assert "conversation context:" in detail
    assert "role: user" in detail
    assert "projection order: 0" in detail
    assert (
        "event: ab7cecd4-bcd7-5d96-ad7f-7248dfc97d87 (tests/data/conversation/valid_events.jsonl:1)"
        in detail
    )
    assert "next message: assistant" in detail
    assert "projection source: tests/data/transcript/cliptools_sample.md" in detail

    follow_up = projection.render_detail("828af538-2252-5e11-8650-a396b6e091d0", graph)
    assert "previous message: user" in follow_up
    assert "projection order: 1" in follow_up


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


def _make_test_node(node_id: str, *, type_: str = "definition", name: Optional[str] = None, hints: Optional[Dict[str, Optional[str]]] = None) -> Node:
    return Node(
        type=type_,
        id=node_id,
        name=name or node_id,
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="markdown", content=f"content {node_id}"),
        meta=MetaSection(
            tags=[],
            created=None,
            modified=None,
            role=None,
            state=None,
            thread=None,
            projection_hints=hints,
            order=None,
            lineage=None,
        ),
    )


def test_warnings_reference_reducer_invariants() -> None:
    graph = BackboneGraph()
    anchor_hint = {"source": "test", "path": "dup-path", "anchor": "dup-anchor"}
    duplicate_a = _make_test_node("dup-a", name="Duplicate A", hints=anchor_hint)
    duplicate_b = _make_test_node("dup-b", name="Duplicate B", hints=anchor_hint)
    missing_anchor = _make_test_node("missing-anchor", name="Missing Anchor", hints={"source": "test"})
    orphan_annotation = _make_test_node("orphan-ann", type_="annotation", name="Orphan Annotation", hints=None)

    graph.add_node(duplicate_a)
    graph.add_node(duplicate_b)
    graph.add_node(missing_anchor)
    graph.add_node(orphan_annotation)

    graph.node_event_ids.update(
        {
            "dup-a": "e-dup-a",
            "dup-b": "e-dup-b",
            "missing-anchor": "e-missing-anchor",
            "orphan-ann": "e-orphan-ann",
        }
    )
    graph.event_locations.update(
        {
            "e-dup-a": ("tests/data/identity_warnings/bad_identity.jsonl", 1),
            "e-dup-b": ("tests/data/identity_warnings/bad_identity.jsonl", 2),
            "e-missing-anchor": ("tests/data/identity_warnings/bad_identity.jsonl", 3),
            "e-orphan-ann": ("tests/data/identity_warnings/bad_identity.jsonl", 4),
            "e-dangling": ("tests/data/identity_warnings/bad_identity.jsonl", 5),
        }
    )

    graph.edges["dangling"] = GraphEdge(
        id="dangling",
        type="semantic",
        from_id="ghost-node",
        to_id="missing-anchor",
        role=None,
        projection=None,
        meta=None,
    )
    graph.edge_event_ids["dangling"] = "e-dangling"

    detail = render_detail("dup-a", graph)
    assert "- 2 nodes share anchor dup-anchor at test/dup-path" in detail
    assert "-> see schema/reducer.md (ID uniqueness)" in detail
    assert "nodes declare projection hints without anchors" in detail
    assert "-> see schema/projection.md#identity-rules" in detail
    assert "orphan annotations remain" in detail
    assert "-> see schema/projection.md#anchor-model" in detail
    assert "edges reference missing nodes" in detail
    assert "-> see schema/reducer.md (Node existence invariant)" in detail
    assert "e-missing-anchor (tests/data/identity_warnings/bad_identity.jsonl:3)" in detail
    assert "e-dup-a (tests/data/identity_warnings/bad_identity.jsonl:1)" in detail
    assert "e-dup-b (tests/data/identity_warnings/bad_identity.jsonl:2)" in detail
    assert "e-orphan-ann (tests/data/identity_warnings/bad_identity.jsonl:4)" in detail
    assert "First duplicate anchor" in detail
    assert "Second duplicate anchor" in detail
    assert "Projected without anchor" in detail
    assert "Stranded note" in detail
