from pathlib import Path
import shutil

import pytest

from rhizome.flows.simple_flow import build_flow
from rhizome.projection.identity import anchor_uuid
from rhizome.workspace import RHIZOME_ROOT_MARKER, write_default_workspace_configuration
from tests.flow_constants import FLOW_PROJECTION_PATH


def test_flow_nodes_carry_projection_hints(tmp_path: Path) -> None:
    (tmp_path / RHIZOME_ROOT_MARKER).mkdir(exist_ok=True)
    ((tmp_path / RHIZOME_ROOT_MARKER) / "manifest.json").write_text('{"format": "rhizome-workspace", "version": 1}\n', encoding="utf-8")
    write_default_workspace_configuration(tmp_path)
    spec_path = Path("tests/data/flows/simple_flow_spec.yaml")
    output_dir = tmp_path / "out"
    events = build_flow(spec_path, output_dir)

    node_events = [e for e in events if e["type"] == "node_created"]
    assert node_events, "expected node_created events from flow instantiation"

    for evt in node_events:
        node = evt["payload"]["node"]
        hints = node["meta"]["projection_hints"]
        anchor = hints["anchor"]
        expected_uuid = anchor_uuid("flow", FLOW_PROJECTION_PATH, anchor)
        assert node["id"] == expected_uuid
        assert hints == {
            "source": "flow",
            "path": FLOW_PROJECTION_PATH,
            "anchor": anchor,
            "slug": anchor,
            "uuid": expected_uuid,
        }
        projection_meta = evt["metadata"]["projection"]
        assert projection_meta["origin"] == "flow"
        assert projection_meta["path"] == FLOW_PROJECTION_PATH
        assert projection_meta["anchor"] == anchor
        assert projection_meta["uuid"] == expected_uuid


def test_flow_rejects_semantic_cycles(tmp_path: Path) -> None:
    spec_path = tmp_path / "cycle.yaml"
    spec_path.write_text(
        """\
definitions_dir: examples/simple_flow
timestamp: "2025-01-01T00:00:00Z"

nodes:
  - id: flow-a
    ref: user_story
  - id: flow-b
    ref: sequence_operator

edges:
  - id: edge-a-b
    type: semantic
    from: flow-a
    to: flow-b
  - id: edge-b-a
    type: semantic
    from: flow-b
    to: flow-a
""",
        encoding="utf-8",
    )

    with pytest.raises(ValueError) as excinfo:
        build_flow(spec_path, tmp_path / "out")

    msg = str(excinfo.value)
    assert "flow instantiation failed reducer validation" in msg
    assert "semantic DAG constraint" in msg
