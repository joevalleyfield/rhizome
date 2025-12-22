from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

from behave import then, when
from tests.flow_constants import FLOW_NODE_IDS
from features.steps.workspace_helpers import ensure_workspace_root


@when("I build the flow into a temp directory")
def step_when_build_flow_tmp(context):  # type: ignore[no-untyped-def]
    tmp_dir = Path(tempfile.mkdtemp(prefix="rhizome-flow-"))
    context.output_dir = tmp_dir
    ensure_workspace_root(tmp_dir)
    # Reuse existing step by calling build_flow directly via Python module CLI
    subprocess.run(
        [
            "python",
            "-c",
            (
                "from rhizome.flows.simple_flow import build_flow;"
                "import pathlib; build_flow(pathlib.Path('"
                + str(context.spec_path)
                + "'), pathlib.Path('"
                + str(tmp_dir)
                + "'))"
            ),
        ],
        check=True,
    )
    context.events_path = tmp_dir / "events.jsonl"


@when("I save a snapshot from that flow's events")
def step_when_save_snapshot(context):  # type: ignore[no-untyped-def]
    context.snapshot_path = context.output_dir / "snapshot.json"
    subprocess.run(
        [
            "python",
            "-m",
            "rhizome.tools.snapshot",
            "save",
            "--log",
            str(context.events_path),
            "--out",
            str(context.snapshot_path),
        ],
        check=True,
    )


@then("the snapshot file exists")
def step_then_snapshot_exists(context):  # type: ignore[no-untyped-def]
    assert context.snapshot_path.exists(), "snapshot file missing"
    loaded = json.loads(context.snapshot_path.read_text(encoding="utf-8"))
    assert "nodes" in loaded and "edges" in loaded


@then("viewing the snapshot prints a graph summary with {nodes:d} nodes and {edges:d} edges")
def step_then_view_snapshot(context, nodes, edges):  # type: ignore[no-untyped-def]
    result = subprocess.run(
        [
            "python",
            "-m",
            "rhizome.tools.snapshot",
            "view",
            "--snapshot",
            str(context.snapshot_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    output = result.stdout.strip()
    assert f"Nodes ({nodes}):" in output, output
    assert f"Edges ({edges}):" in output, output
    # Basic detail check
    for keyword in FLOW_NODE_IDS.values():
        assert keyword in output, f"missing node {keyword} in output"


@then("viewing the snapshot as DOT prints a graph with {nodes:d} nodes and {edges:d} edges")
def step_then_view_snapshot_dot(context, nodes, edges):  # type: ignore[no-untyped-def]
    result = subprocess.run(
        [
            "python",
            "-m",
            "rhizome.tools.snapshot",
            "view",
            "--snapshot",
            str(context.snapshot_path),
            "--format",
            "dot",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    output = result.stdout.strip().splitlines()
    node_lines = [
        line
        for line in output
        if "[" in line and "->" not in line and "_rhizome_legend_" not in line
    ]
    edge_lines = [line for line in output if "->" in line]
    assert len(node_lines) == nodes, output
    assert len(edge_lines) == edges, output
