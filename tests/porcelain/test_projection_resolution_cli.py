from __future__ import annotations

from pathlib import Path

from rhizome.nodes import BodySection, MetaSection, Node, SemanticSection
from rhizome.porcelain.cli import _resolve_node


def test_resolve_node_prefers_projection_uuid(tmp_path: Path) -> None:
    nodes_dir = tmp_path / "nodes"
    nodes_dir.mkdir(parents=True, exist_ok=True)
    node = Node(
        type="definition",
        id="node-1",
        name=None,
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="markdown", content="body"),
        meta=MetaSection(tags=["test"], projection_hints={"uuid": "uuid-123", "anchor": "slug-id", "source": "markdown"}),
    )
    path = nodes_dir / "node-1.yaml"
    from rhizome.nodes import dump_node
    dump_node(node, path)

    resolved = _resolve_node("uuid-123", nodes_dir, allow_prefix=False, allow_prompt=False)
    assert resolved.id == "node-1"


def test_resolve_node_allows_uuid_prefix(tmp_path: Path) -> None:
    nodes_dir = tmp_path / "nodes"
    nodes_dir.mkdir(parents=True, exist_ok=True)
    node = Node(
        type="definition",
        id="node-2",
        name=None,
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="markdown", content="body"),
        meta=MetaSection(tags=["test"], projection_hints={"uuid": "abcd-1234", "anchor": "slug", "source": "markdown"}),
    )
    from rhizome.nodes import dump_node

    dump_node(node, nodes_dir / "node-2.yaml")
    resolved = _resolve_node("abcd", nodes_dir, allow_prefix=True, allow_prompt=False)
    assert resolved.id == "node-2"
