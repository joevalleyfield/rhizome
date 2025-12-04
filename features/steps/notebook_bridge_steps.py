from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from behave import given, then, when

from features.steps.projection_helpers import normalize_event_sequence
from rhizome.notebook.bridge import session_to_events
from rhizome.tools.notebook_bridge import _load_session


@given('the notebook fixture "{path}"')
def step_notebook_fixture(context, path: str) -> None:
    context.notebook_fixture = Path(path)
    assert context.notebook_fixture.exists(), f"notebook fixture missing: {context.notebook_fixture}"


@when("I bridge the fixture to a temporary log via the CLI")
def step_bridge_notebook_cli(context) -> None:
    fixture = getattr(context, "notebook_fixture")
    with tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False) as tmp:
        log_path = Path(tmp.name)
    cmd = [
        sys.executable,
        "-m",
        "rhizome.tools.notebook_bridge",
        "--in",
        str(fixture),
        "--log",
        str(log_path),
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    context.notebook_cli_log = log_path


@then("the notebook CLI events should match the API session events")
def step_compare_notebook_events(context) -> None:
    log_path = getattr(context, "notebook_cli_log")
    lines = [line for line in log_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    cli_events = [json.loads(line) for line in lines]
    session = _load_session(getattr(context, "notebook_fixture"), None)
    api_events = [dict(event) for event in session_to_events(session)]
    normalized_cli = normalize_event_sequence(cli_events)
    normalized_api = normalize_event_sequence(api_events)
    assert normalized_cli == normalized_api, "notebook CLI output diverged from session_to_events"
