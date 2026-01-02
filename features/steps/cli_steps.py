from __future__ import annotations

import json
import shlex
import subprocess
import sys
from pathlib import Path

from behave import then, when

from rhizome.workspace import default_event_log_path


@when('I run "{command}" allowing failure')
def step_run_cli_allow_failure(context, command: str) -> None:  # type: ignore[no-untyped-def]
    workdir: Path = getattr(context, "working_dir", Path("."))
    parts = shlex.split(command)
    if parts and parts[0] == "rhizome":
        parts = parts[1:]
    full_cmd = [sys.executable, "-m", "rhizome.porcelain.cli"] + parts
    proc = subprocess.run(  # nosec: B603
        full_cmd,
        cwd=workdir,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    context.last_returncode = proc.returncode  # type: ignore[attr-defined]
    context.last_stdout = proc.stdout  # type: ignore[attr-defined]
    context.last_stderr = proc.stderr  # type: ignore[attr-defined]
    context.last_command = command  # type: ignore[attr-defined]


@when("I append a node_created event via the event log CLI")
def step_append_node_via_event_log_cli(context) -> None:  # type: ignore[no-untyped-def]
    workdir: Path = getattr(context, "working_dir", Path("."))
    log_path = default_event_log_path(workdir)
    event = {
        "id": "50000000-0000-0000-0000-000000000001",
        "ts": "2025-11-17T17:25:00Z",
        "type": "node_created",
        "payload": {
            "node": {
                "type": "definition",
                "id": "frontier-mismatch-node",
                "name": "Frontier Mismatch",
                "semantic": {"inputs": [], "outputs": [], "edges": []},
                "body": {"format": "markdown", "content": "Frontier mismatch body"},
                "meta": {"tags": []},
            }
        },
    }
    proc = subprocess.run(  # nosec: B603
        [sys.executable, "-m", "rhizome.tools.event_log", "append", "--log", str(log_path)],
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


@then('the command should refuse with reason "{reason}"')
def step_assert_refusal_reason(context, reason: str) -> None:  # type: ignore[no-untyped-def]
    stdout = getattr(context, "last_stdout", "")
    stderr = getattr(context, "last_stderr", "")
    if stdout.strip().startswith("{"):
        payload = json.loads(stdout)
        assert payload.get("status") == "refused", payload
        assert payload.get("reason") == reason, payload
        return
    combined = f"{stdout}\n{stderr}"
    assert reason in combined, combined
