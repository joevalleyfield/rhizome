from pathlib import Path

from rhizome.event_log import replay_events
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.nodes import BodySection, MetaSection, Node, SemanticSection
from rhizome.view import LEGEND_ENTRIES, view_graph_dot
from tests.flow_constants import FLOW_NODE_IDS


def test_view_graph_dot_outputs_edges_and_nodes() -> None:
    log_path = Path("tests/data/events/simple_flow.jsonl")
    graph = reduce_events(BackboneGraph(), replay_events(log_path))
    dot = view_graph_dot(graph)
    assert FLOW_NODE_IDS["story"] in dot
    assert FLOW_NODE_IDS["compute"] in dot
    assert 'edge-first' not in dot  # edges are represented as arrows, not ids
    assert f'"{FLOW_NODE_IDS["sequence"]}" -> "{FLOW_NODE_IDS["story"]}"' in dot


def _build_node(node_id: str, node_type: str, body_format: str = "text", body_content: object = "") -> Node:
    return Node(
        type=node_type,
        id=node_id,
        name=None,
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format=body_format, content=body_content),
        meta=MetaSection(tags=[]),
    )


def test_view_graph_dot_includes_legend_entries() -> None:
    dot = view_graph_dot(BackboneGraph())
    assert "subgraph cluster_legend" in dot
    positions = [dot.index(f'"_rhizome_legend_{key}"') for key, _ in LEGEND_ENTRIES]
    assert positions == sorted(positions)


def test_view_graph_dot_applies_canonical_styles() -> None:
    graph = BackboneGraph()
    graph.add_node(_build_node("def_node", "definition"))
    graph.add_node(_build_node("inst_node", "instance"))
    graph.add_node(_build_node("annotation_node", "annotation"))
    graph.add_node(
        _build_node(
            "cell_node",
            "instance",
            body_format="cell",
            body_content={
                "cell": {
                    "cell_type": "code",
                    "language": "python",
                }
            },
        )
    )
    dot = view_graph_dot(graph)
    assert (
        '"def_node" [label="def_node\\n(definition)" shape="ellipse" style="filled" '
        'color="dodgerblue4" fillcolor="aliceblue"];' in dot
    )
    assert (
        '"inst_node" [label="inst_node\\n(instance)" shape="ellipse" style="filled" '
        'color="seagreen4" fillcolor="honeydew2"];' in dot
    )
    assert (
        '"annotation_node" [label="annotation_node\\n(annotation)" shape="note" '
        'style="filled,dashed" color="gray40" fillcolor="gray95"];' in dot
    )
    assert (
        '"cell_node" [label="cell_node\\n(code)\\n[python]" shape="box" '
        'style="rounded,filled" color="saddlebrown" fillcolor="lemonchiffon"];' in dot
    )
