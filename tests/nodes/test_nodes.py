from pathlib import Path

import pytest

from rhizome.nodes import NodeValidationError, load_node


def test_load_valid_definition_node() -> None:
    path = Path("examples/simple_flow/compute_velocity.yaml")
    node = load_node(path)

    assert node.type == "definition"
    assert node.id
    assert node.name == "compute_velocity"
    assert len(node.semantic.inputs) == 2
    assert node.semantic.outputs[0].name == "velocity"
    assert node.body.format == "python"
    assert "compute_velocity" in node.body.content
    assert "physics" in node.meta.tags


def test_missing_required_sections_raises(tmp_path: Path) -> None:
    path = tmp_path / "bad_node.yaml"
    path.write_text(
        """
type: definition
id: "1234"
name: "broken"
body:
  format: markdown
  content: "missing semantic and meta"
""".lstrip(),
        encoding="utf-8",
    )

    with pytest.raises(NodeValidationError):
        load_node(path)

