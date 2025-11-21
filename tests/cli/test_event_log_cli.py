from __future__ import annotations

import json
import subprocess
from pathlib import Path


def test_cli_append_and_replay(tmp_path: Path) -> None:
    log_path = tmp_path / "events.jsonl"

    event = {
        "id": "30000000-0000-0000-0000-000000000001",
        "ts": "2025-11-17T17:24:00Z",
        "type": "meta_attached",
        "payload": {
            "target_type": "node",
            "target_id": "node-cli-test",
            "meta": {"tag": "cli-test"},
        },
    }

    append_proc = subprocess.run(  # nosec: B603
        ["python", "-m", "rhizome.tools.event_log", "append", "--log", str(log_path)],
        input=json.dumps(event).encode("utf-8"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    assert append_proc.returncode == 0, append_proc.stderr.decode("utf-8")

    replay_proc = subprocess.run(  # nosec: B603
        ["python", "-m", "rhizome.tools.event_log", "replay", "--log", str(log_path)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    assert replay_proc.returncode == 0, replay_proc.stderr.decode("utf-8")

    lines = replay_proc.stdout.decode("utf-8").splitlines()
    assert len(lines) == 1
    replayed = json.loads(lines[0])
    assert replayed["id"] == event["id"]

