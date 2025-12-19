from __future__ import annotations

from pathlib import Path

import yaml
from behave import given, then, when

from rhizome.event_log import replay_events
from rhizome.flows.simple_flow import build_flow
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.workspace import RHIZOME_ROOT_MARKER
import shutil
import subprocess


@given('a flow spec at "{spec_path}"')
def step_given_flow_spec(context, spec_path):  # type: ignore[no-untyped-def]
    context.spec_path = Path(spec_path).resolve()
    assert context.spec_path.exists(), f"Spec path missing: {context.spec_path}"


@when('I build the flow into "{output_dir}"')
def step_when_build_flow(context, output_dir):  # type: ignore[no-untyped-def]
    context.output_dir = Path(output_dir).resolve()
    if context.output_dir.exists():
        shutil.rmtree(context.output_dir)
    context.output_dir.mkdir(parents=True, exist_ok=True)
    (context.output_dir / RHIZOME_ROOT_MARKER).touch()
    events = build_flow(context.spec_path, context.output_dir)
    context.events = events
    context.events_path = context.output_dir / "events.jsonl"
    if hasattr(context, "cleanup_paths"):
        context.cleanup_paths.append(context.output_dir)


@when('I build the flow via CLI into "{output_dir}"')
def step_when_build_flow_cli(context, output_dir):  # type: ignore[no-untyped-def]
    context.output_dir = Path(output_dir).resolve()
    if context.output_dir.exists():
        shutil.rmtree(context.output_dir)
    context.output_dir.mkdir(parents=True, exist_ok=True)
    (context.output_dir / RHIZOME_ROOT_MARKER).touch()
    subprocess.run(
        [
            "python",
            "-m",
            "rhizome.tools.flow",
            "build",
            "--spec",
            str(context.spec_path),
            "--out",
            str(context.output_dir),
        ],
        check=True,
    )
    context.events_path = context.output_dir / "events.jsonl"
    if hasattr(context, "cleanup_paths"):
        context.cleanup_paths.append(context.output_dir)


@then('the events file exists with {count:d} entries')
def step_then_events_file(context, count):  # type: ignore[no-untyped-def]
    assert context.output_dir.exists(), "Output dir missing"
    events_path = context.output_dir / "events.jsonl"
    assert events_path.exists(), "events.jsonl missing"
    lines = events_path.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == count, f"Expected {count} events, got {len(lines)}"
    # Sanity check that JSONL parses
    for line in lines:
        yaml.safe_load(line)


@then('replaying the events yields a graph with {nodes:d} nodes and {edges:d} edges')
def step_then_replay_graph(context, nodes, edges):  # type: ignore[no-untyped-def]
    events_iter = replay_events(context.events_path)
    graph = reduce_events(BackboneGraph(), events_iter)
    assert len(graph.nodes) == nodes, f"expected {nodes} nodes, got {len(graph.nodes)}"
    assert len(graph.edges) == edges, f"expected {edges} edges, got {len(graph.edges)}"
