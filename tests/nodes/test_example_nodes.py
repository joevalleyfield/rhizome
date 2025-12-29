from pathlib import Path
from typing import List

import pytest

from rhizome.nodes import NodeValidationError, dump_node, load_node


EXAMPLE_NODE_PATHS: List[Path] = [
    Path("examples/simple_flow/compute_velocity.yaml"),
    Path("examples/simple_flow/user_story.yaml"),
    Path("examples/simple_flow/sequence_operator.yaml"),
]


@pytest.mark.parametrize("node_path", EXAMPLE_NODE_PATHS)
def test_example_nodes_load_and_have_required_fields(node_path: Path) -> None:
    assert node_path.exists(), f"example node file missing: {node_path}"

    node = load_node(node_path)

    # Basic structural checks aligned with schema/node.md.
    assert node.type in {"definition", "instance", "annotation"}
    assert isinstance(node.id, str) and node.id

    # Semantic section must exist with lists for inputs/outputs/edges.
    assert node.semantic is not None
    assert isinstance(node.semantic.inputs, list)
    assert isinstance(node.semantic.outputs, list)
    assert isinstance(node.semantic.edges, list)

    # Body must have a format and content string.
    assert isinstance(node.body.format, str) and node.body.format
    assert isinstance(node.body.content, str)

    # Meta section must have tags list (possibly empty).
    assert isinstance(node.meta.tags, list)


def test_example_nodes_are_valid_schema(tmp_path: Path) -> None:
    """Defensive check: loading should not raise validation errors.

    This test iterates the example nodes and ensures ``load_node`` behaves
    consistently across them. Round-trip semantics are intentionally deferred
    until a dedicated dump helper exists in ``rhizome.nodes``.
    """

    for node_path in EXAMPLE_NODE_PATHS:
        try:
            load_node(node_path)
        except NodeValidationError as exc:  # pragma: no cover - should not happen
            raise AssertionError(f"example node {node_path} failed validation: {exc}") from exc


@pytest.mark.parametrize("node_path", EXAMPLE_NODE_PATHS)
def test_example_nodes_round_trip(tmp_path: Path, node_path: Path) -> None:
    """Nodes should survive a load → dump → load round trip.

    This asserts structural equivalence and exact body.content equality.
    Deterministic key ordering is handled by ``dump_node``.
    """

    original = load_node(node_path)

    out_path = tmp_path / node_path.name
    dump_node(original, out_path)

    round_tripped = load_node(out_path)

    assert round_tripped.type == original.type
    assert round_tripped.id == original.id
    assert round_tripped.semantic == original.semantic
    assert round_tripped.meta == original.meta
    assert round_tripped.body.format == original.body.format
    assert round_tripped.body.content == original.body.content
