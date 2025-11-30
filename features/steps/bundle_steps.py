from __future__ import annotations

import json
from pathlib import Path

from behave import then, when

from rhizome.bundles import Bundle
from rhizome.event_log import replay_events
from rhizome.graph import BackboneGraph, reduce_events
from tests.flow_constants import FLOW_NODE_IDS


@when("I create a bundle file selecting the sequence and story nodes")
def step_when_create_bundle_file(context):  # type: ignore[no-untyped-def]
    bundle = Bundle(
        id="bundle-demo",
        name="demo",
        nodes=[FLOW_NODE_IDS["sequence"], FLOW_NODE_IDS["story"]],
        edges=["edge-first"],
        events=[],
    )
    bundle_path = context.output_dir / "bundle.yaml"
    data = {
        "id": bundle.id,
        "name": bundle.name,
        "nodes": bundle.nodes,
        "edges": bundle.edges,
        "events": bundle.events,
        "metadata": bundle.metadata,
    }
    bundle_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    context.bundle_path = bundle_path
    if hasattr(context, "cleanup_paths"):
        context.cleanup_paths.append(bundle_path)


@when("I run the bundle CLI to produce a provenance slice")
def step_when_run_bundle_cli(context):  # type: ignore[no-untyped-def]
    sublog_path = context.output_dir / "bundle_sublog.jsonl"
    context.sublog_path = sublog_path
    import subprocess

    subprocess.run(
        [
            "python",
            "-m",
            "rhizome.tools.bundle",
            "provenance",
            "--bundle",
            str(context.bundle_path),
            "--log",
            str(context.events_path),
            "--out",
            str(sublog_path),
        ],
        check=True,
    )
    if hasattr(context, "cleanup_paths"):
        context.cleanup_paths.append(sublog_path)


@then("the sublog file exists with {count:d} events")
def step_then_sublog_exists(context, count):  # type: ignore[no-untyped-def]
    assert context.sublog_path.exists(), "sublog missing"
    lines = context.sublog_path.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == count, f"expected {count} events, got {len(lines)}"
    for line in lines:
        json.loads(line)


@then("replaying the sublog yields a graph with {nodes:d} nodes and {edges:d} edges")
def step_then_replay_sublog(context, nodes, edges):  # type: ignore[no-untyped-def]
    graph = reduce_events(BackboneGraph(), replay_events(context.sublog_path))
    assert len(graph.nodes) == nodes
    assert len(graph.edges) == edges
    if hasattr(context, "cleanup_paths"):
        # Clean up the flow output directory containing the sublog.
        context.cleanup_paths.append(context.output_dir)
