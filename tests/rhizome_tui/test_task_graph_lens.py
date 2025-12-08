from pathlib import Path
from typing import Optional

from rhizome.task_graph_snapshot import load_graph_from_snapshot_path
from rhizome_tui.projection import TaskGraphProjection
from rhizome_tui.substrate import DetailDocument


def _load_task_graph():
    return load_graph_from_snapshot_path(Path("tests/data/task_graph_fixture.json"))


def _node_kind(node) -> Optional[str]:
    content = node.body.content
    if isinstance(content, dict):
        kind = content.get("kind")
        if isinstance(kind, str):
            return kind
    return None


def test_task_graph_projection_groups_by_kind() -> None:
    graph = _load_task_graph()
    projection = TaskGraphProjection()

    tree = projection.render_tree(graph)

    assert [root.label for root in tree.roots] == ["Templates (3)", "Instances (3)", "Capabilities (2)"]
    assert tree.roots[0].children[0].label.startswith("📄")
    assert tree.roots[2].children[-1].node_id.startswith("cap:")


def test_task_graph_filters_include_node_and_edge_types() -> None:
    graph = _load_task_graph()
    projection = TaskGraphProjection()
    state = projection.filters(graph)

    names = {desc["name"] for desc in state.descriptors()}
    assert {"hide_templates", "hide_instances", "hide_capabilities", "edge_depends_on", "edge_enables", "edge_instantiates"} <= names

    state.toggle("hide_templates")
    filtered = state.apply(graph)
    assert all(_node_kind(node) != "template" for node in filtered)

    state.toggle("hide_templates")
    state.toggle("edge_depends_on")
    filtered = state.apply(graph)
    ids = {node.id for node in filtered}
    assert ids == {
        "tests/data/task_examples/open/ci-example-task-followup.md",
        "tests/data/task_examples/open/ci-example-task-template.md",
    }


def test_task_graph_detail_renders_dependencies_and_provenance() -> None:
    graph = _load_task_graph()
    projection = TaskGraphProjection()

    detail = projection.render_detail("tests/data/task_examples/open/ci-example-task-followup.md", graph)
    text = detail.render_text() if isinstance(detail, DetailDocument) else str(detail)

    assert "Identity:" in text
    assert "Dependencies:" in text
    assert "depends_on -> tests/data/task_examples/open/ci-example-task-template.md" in text
    assert "Capabilities:" in text
    assert "task graph navigation" in text
    assert "Anchors:" in text
    assert "tests/data/task_examples/open/ci-example-task-followup.md" in text
    assert "Provenance:" in text
    assert "task_template:v0" in text
    assert "Graph edges:" in text
    assert "instantiates" in text
