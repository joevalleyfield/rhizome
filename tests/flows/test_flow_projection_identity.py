from pathlib import Path

from rhizome.flows.simple_flow import build_flow
from rhizome.projection.identity import anchor_uuid


def test_flow_nodes_carry_projection_hints(tmp_path: Path) -> None:
    spec_path = Path("tests/data/flows/simple_flow_spec.yaml")
    output_dir = tmp_path / "out"
    events = build_flow(spec_path, output_dir)

    node_events = [e for e in events if e["type"] == "node_created"]
    assert node_events, "expected node_created events from flow instantiation"

    for evt in node_events:
        node = evt["payload"]["node"]
        hints = node["meta"]["projection_hints"]
        expected_uuid = anchor_uuid("flow", str(spec_path), node["id"])
        assert hints == {
            "source": "flow",
            "path": str(spec_path),
            "anchor": node["id"],
            "uuid": expected_uuid,
        }
