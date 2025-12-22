from __future__ import annotations

import json
import subprocess
from pathlib import Path

from behave import given, then, when

from features.steps.workspace_helpers import ensure_workspace_root

@given("an empty event log file for the CLI")
def step_empty_event_log_cli(context) -> None:  # type: ignore[no-untyped-def]
    tmp_dir = Path(getattr(context, "tmp_dir", None) or ".behave-tmp-cli")
    tmp_dir.mkdir(parents=True, exist_ok=True)
    ensure_workspace_root(tmp_dir)
    log_path = tmp_dir / "events.jsonl"
    if log_path.exists():
        log_path.unlink()
    context.log_path = log_path  # type: ignore[attr-defined]


@when("I append a valid event via the CLI")
def step_append_event_via_cli(context) -> None:  # type: ignore[no-untyped-def]
    log_path: Path = context.log_path  # type: ignore[assignment]

    event = {
        "id": "20000000-0000-0000-0000-000000000001",
        "ts": "2025-11-17T17:24:00Z",
        "type": "meta_attached",
        "payload": {
            "target_type": "node",
            "target_id": "node-cli",
            "meta": {"tag": "cli-demo"},
        },
    }

    proc = subprocess.run(  # nosec: B603
        ["python", "-m", "rhizome.tools.event_log", "append", "--log", str(log_path)],
        input=json.dumps(event).encode("utf-8"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    context.append_returncode = proc.returncode  # type: ignore[attr-defined]
    context.append_stderr = proc.stderr.decode("utf-8")  # type: ignore[attr-defined]


@then("replaying the log via the CLI should yield that event")
def step_replay_via_cli(context) -> None:  # type: ignore[no-untyped-def]
    log_path: Path = context.log_path  # type: ignore[assignment]

    proc = subprocess.run(  # nosec: B603
        ["python", "-m", "rhizome.tools.event_log", "replay", "--log", str(log_path)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )

    assert context.append_returncode == 0  # type: ignore[attr-defined]
    assert proc.returncode == 0

    lines = proc.stdout.decode("utf-8").splitlines()
    assert len(lines) == 1
    replayed = json.loads(lines[0])
    assert replayed["id"] == "20000000-0000-0000-0000-000000000001"
