from __future__ import annotations

import json
from pathlib import Path

from behave import then
from rhizome.event_log import replay_events
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.projection.source_tree import plan_source_tree_changes
from rhizome.workspace import default_event_log_path

from features.steps.projection_helpers import normalize_event_sequence


@then("the source-tree projection plan matches the API plan")
def step_source_tree_plan_matches_api(context) -> None:
    workdir: Path = getattr(context, "working_dir", Path("."))
    nodes_dir = workdir / "nodes"
    output = getattr(context, "last_stdout", "").strip()
    assert output, "expected CLI to emit the planned events as JSON"
    cli_events = json.loads(output)

    canonical = BackboneGraph()
    log_path = default_event_log_path(workdir)
    if log_path.exists():
        reduce_events(canonical, replay_events(log_path))

    api_events = plan_source_tree_changes(nodes_dir, canonical)
    normalized_cli = normalize_event_sequence(cli_events)
    normalized_api = normalize_event_sequence(api_events)

    assert normalized_cli == normalized_api, "source-tree CLI plan does not match the API planner"
