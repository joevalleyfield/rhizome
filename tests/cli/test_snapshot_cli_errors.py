from pathlib import Path
import subprocess
import sys


def test_snapshot_view_reports_invalid_event_log() -> None:
    log_path = Path("tests/data/conversation/invalid_missing_projection_order.jsonl")
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "rhizome.tools.snapshot",
            "view",
            "--log",
            str(log_path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode != 0, "snapshot view should exit non-zero on invalid logs"
    stderr = result.stderr.strip()
    assert stderr, "expected error output on stderr"
    assert "invalid event log" in stderr.lower()
