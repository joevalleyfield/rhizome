from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from behave import then, when

from rhizome.projection.frontier import load_projection_frontier, projection_base_snapshot_path
from rhizome.workspace import default_event_log_path


@when("I append a node_created event via the porcelain log append command")
def step_append_node_via_porcelain(context) -> None:  # type: ignore[no-untyped-def]
    workdir: Path = getattr(context, "working_dir", Path("."))
    log_path = default_event_log_path(workdir)
    event = {
        "id": "40000000-0000-0000-0000-000000000001",
        "ts": "2025-11-17T17:24:00Z",
        "type": "node_created",
        "payload": {
            "node": {
                "type": "definition",
                "id": "auto-advance-node",
                "name": "Auto Advance",
                "semantic": {"inputs": [], "outputs": [], "edges": []},
                "body": {"format": "markdown", "content": "Auto advance body"},
                "meta": {"tags": []},
            }
        },
    }
    proc = subprocess.run(  # nosec: B603
        [sys.executable, "-m", "rhizome.porcelain.cli", "log", "--log", str(log_path), "append"],
        input=json.dumps(event),
        cwd=workdir,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    context.last_stdout = proc.stdout  # type: ignore[attr-defined]
    context.last_stderr = proc.stderr  # type: ignore[attr-defined]


@then('the projection frontier for "{projection}" should be synchronized')
def step_projection_frontier_synced(context, projection: str) -> None:  # type: ignore[no-untyped-def]
    workdir: Path = getattr(context, "working_dir", Path("."))
    frontier = load_projection_frontier(workdir, projection)
    assert frontier is not None, f"missing frontier for {projection}"
    assert frontier.synced is True, f"projection frontier not synced: {frontier}"
    assert frontier.log_length >= 1, f"unexpected log length: {frontier.log_length}"


@then('the projection base snapshot for "{projection}" should exist')
def step_projection_base_snapshot_exists(context, projection: str) -> None:  # type: ignore[no-untyped-def]
    workdir: Path = getattr(context, "working_dir", Path("."))
    base_snapshot = projection_base_snapshot_path(workdir, projection)
    assert base_snapshot.exists(), f"missing base snapshot: {base_snapshot}"
