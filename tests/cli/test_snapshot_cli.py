from __future__ import annotations

import subprocess
from pathlib import Path


def test_snapshot_view_supports_json_and_matches_golden_outputs() -> None:
    log_path = Path("tests/data/events/simple_flow.jsonl")
    fixture_dir = Path("tests/data/viewer")

    commands = [
        (
            [
                "python",
                "-m",
                "rhizome.tools.snapshot",
                "view",
                "--log",
                str(log_path),
                "--format",
                "text",
            ],
            fixture_dir / "snapshot_text.txt",
        ),
        (
            [
                "python",
                "-m",
                "rhizome.tools.snapshot",
                "view",
                "--log",
                str(log_path),
                "--format",
                "dot",
            ],
            fixture_dir / "snapshot_dot.dot",
        ),
        (
            [
                "python",
                "-m",
                "rhizome.tools.snapshot",
                "view",
                "--log",
                str(log_path),
                "--format",
                "json",
            ],
            fixture_dir / "snapshot.json",
        ),
    ]

    for cmd, fixture_path in commands:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)  # nosec: B603
        assert proc.returncode == 0, proc.stderr.decode("utf-8")
        output = proc.stdout.decode("utf-8")
        expected = fixture_path.read_text(encoding="utf-8")
        assert output == expected
