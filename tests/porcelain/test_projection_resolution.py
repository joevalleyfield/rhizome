from pathlib import Path

from rhizome.nodes import BodySection, MetaSection, Node, SemanticSection, dump_node
from rhizome.porcelain.cli import _resolve_node


def test_resolve_node_by_projection_uuid(tmp_path: Path) -> None:
    nodes_dir = tmp_path / "nodes"
    nodes_dir.mkdir()

    node = Node(
        type="annotation",
        id="slug-id",
        name="My Node",
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="markdown", content="hi"),
        meta=MetaSection(tags=["test"], projection_hints={"uuid": "uuid-123", "anchor": "slug-id", "source": "markdown"}),
    )
    dump_node(node, nodes_dir / "node.yaml")

    resolved = _resolve_node("uuid-123", nodes_dir, allow_prefix=False, allow_prompt=False)
    assert resolved.id == "slug-id"
