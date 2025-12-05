from __future__ import annotations

import subprocess
from pathlib import Path

from behave import given, then, when


@when('I view the graph via the viewer CLI as "{fmt}"')
def step_when_view_graph(context, fmt):  # type: ignore[no-untyped-def]
    result = subprocess.run(
        [
            "python",
            "-m",
            "rhizome.tools.viewer",
            "graph",
            "--log",
            str(context.events_path),
            "--format",
            fmt,
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    if fmt == "dot":
        context.viewer_graph_dot = result.stdout
    else:
        context.viewer_graph_text = result.stdout


@when("I view the events via the viewer CLI")
def step_when_view_events(context):  # type: ignore[no-untyped-def]
    result = subprocess.run(
        [
            "python",
            "-m",
            "rhizome.tools.viewer",
            "events",
            "--log",
            str(context.events_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    context.viewer_events = result.stdout


@when('I view the bundle "{bundle_path}" via the viewer CLI')
def step_when_view_bundle(context, bundle_path):  # type: ignore[no-untyped-def]
    bundle_full = Path(bundle_path).resolve()
    result = subprocess.run(
        [
            "python",
            "-m",
            "rhizome.tools.viewer",
            "bundle",
            "--bundle",
            str(bundle_full),
            "--log",
            str(context.events_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    context.viewer_bundle = result.stdout


@given('a warning log at "{log_path}"')
def step_given_warning_log(context, log_path):  # type: ignore[no-untyped-def]
    context.viewer_warning_log = Path(log_path).resolve()


@when("I view projection warnings via the viewer CLI")
def step_when_view_projection_warnings(context):  # type: ignore[no-untyped-def]
    result = subprocess.run(
        [
            "python",
            "-m",
            "rhizome.tools.viewer",
            "warnings",
            "--log",
            str(context.viewer_warning_log),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    context.viewer_warnings = result.stdout


@then('the viewer warnings mention "{snippet}"')
def step_then_viewer_warnings_mention(context, snippet):  # type: ignore[no-untyped-def]
    output = getattr(context, "viewer_warnings", "").strip()
    assert snippet in output, output


@then("the viewer text output lists {nodes:d} nodes and {edges:d} edges")
def step_then_viewer_text_counts(context, nodes, edges):  # type: ignore[no-untyped-def]
    output = context.viewer_graph_text.strip()
    assert f"Nodes ({nodes}):" in output, output
    assert f"Edges ({edges}):" in output, output


@then("the viewer DOT output includes {nodes:d} nodes and {edges:d} edges")
def step_then_viewer_dot_counts(context, nodes, edges):  # type: ignore[no-untyped-def]
    output = context.viewer_graph_dot.strip().splitlines()
    node_lines = [
        line
        for line in output
        if "[" in line and "->" not in line and "_rhizome_legend_" not in line
    ]
    edge_lines = [line for line in output if "->" in line]
    assert len(node_lines) == nodes, output
    assert len(edge_lines) == edges, output


@then("the viewer events output lists {count:d} events")
def step_then_viewer_events(context, count):  # type: ignore[no-untyped-def]
    output = context.viewer_events.strip()
    assert f"Events ({count}):" in output, output


@then('the viewer bundle output mentions "{bundle_id}" and "{edge_id}"')
def step_then_viewer_bundle_mentions(context, bundle_id, edge_id):  # type: ignore[no-untyped-def]
    output = context.viewer_bundle.strip()
    assert bundle_id in output, output
    assert edge_id in output, output
