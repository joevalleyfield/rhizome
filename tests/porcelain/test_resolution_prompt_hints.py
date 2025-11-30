from __future__ import annotations

import subprocess
from pathlib import Path


def test_resolution_prompt_shows_projection_hints(tmp_path: Path, monkeypatch) -> None:
    # Build two nodes with same name but different projection hints to trigger ambiguity.
    nodes_dir = tmp_path / "nodes"
    nodes_dir.mkdir(parents=True, exist_ok=True)

    node_template = """type: definition
id: {id}
name: Duplicate
semantic:
  inputs: []
  outputs: []
  edges: []
body:
  format: markdown
  content: body
meta:
  tags: [test]
  projection_hints:
    source: markdown
    anchor: {anchor}
    uuid: {uuid}
"""
    (nodes_dir / "a.yaml").write_text(node_template.format(id="id-a", anchor="a", uuid="uuid-a"), encoding="utf-8")
    (nodes_dir / "b.yaml").write_text(node_template.format(id="id-b", anchor="b", uuid="uuid-b"), encoding="utf-8")

    # Invoke resolve via porcelain link to trigger prompt; patch stdin to simulate abort.
    # Call resolution helper directly to force ambiguity and capture the error message.
    from rhizome.porcelain import cli as porcelain_cli
    try:
        porcelain_cli._resolve_node("Duplicate", nodes_dir, allow_prefix=False, allow_prompt=False)
    except SystemExit as exc:
        combined = str(exc)
        assert "anchor=a" in combined
        assert "anchor=b" in combined
        assert "uuid=uuid-a" in combined
        assert "uuid=uuid-b" in combined
    else:
        raise AssertionError("Expected ambiguity for Duplicate to trigger projection hint output")
