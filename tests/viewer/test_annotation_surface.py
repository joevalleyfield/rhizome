from __future__ import annotations

import subprocess
from pathlib import Path
from typing import List, Tuple


def test_viewer_surfaces_annotations() -> None:
    log_path = Path("tests/viewer/annotations/events.jsonl")
    fixture_dir = Path("tests/viewer/annotations")

    commands: List[Tuple[List[str], Path]] = [
        (
            [
                "python",
                "-m",
                "rhizome.tools.viewer",
                "graph",
                "--log",
                str(log_path),
                "--format",
                "text",
                "--show-projection",
            ],
            fixture_dir / "graph_text.txt",
        ),
        (
            [
                "python",
                "-m",
                "rhizome.tools.viewer",
                "graph",
                "--log",
                str(log_path),
                "--format",
                "dot",
                "--show-projection",
            ],
            fixture_dir / "graph_dot.dot",
        ),
        (
            [
                "python",
                "-m",
                "rhizome.tools.viewer",
                "graph",
                "--log",
                str(log_path),
                "--format",
                "json",
            ],
            fixture_dir / "graph.json",
        ),
        (
            [
                "python",
                "-m",
                "rhizome.tools.viewer",
                "graph",
                "--snapshot",
                str(fixture_dir / "snapshot.json"),
                "--format",
                "text",
            ],
            fixture_dir / "snapshot_text.txt",
        ),
        (
            [
                "python",
                "-m",
                "rhizome.tools.viewer",
                "graph",
                "--snapshot",
                str(fixture_dir / "snapshot.json"),
                "--format",
                "dot",
            ],
            fixture_dir / "snapshot_dot.dot",
        ),
        (
            [
                "python",
                "-m",
                "rhizome.tools.viewer",
                "graph",
                "--snapshot",
                str(fixture_dir / "snapshot.json"),
                "--format",
                "json",
            ],
            fixture_dir / "snapshot_graph.json",
        ),
        (
            [
                "python",
                "-m",
                "rhizome.tools.viewer",
                "bundle",
                "--bundle",
                str(fixture_dir / "bundle.yaml"),
                "--log",
                str(log_path),
                "--format",
                "text",
            ],
            fixture_dir / "bundle_text.txt",
        ),
        (
            [
                "python",
                "-m",
                "rhizome.tools.viewer",
                "bundle",
                "--bundle",
                str(fixture_dir / "bundle.yaml"),
                "--log",
                str(log_path),
                "--format",
                "dot",
            ],
            fixture_dir / "bundle_dot.dot",
        ),
        (
            [
                "python",
                "-m",
                "rhizome.tools.viewer",
                "bundle",
                "--bundle",
                str(fixture_dir / "bundle.yaml"),
                "--log",
                str(log_path),
                "--format",
                "json",
            ],
            fixture_dir / "bundle.json",
        ),
    ]

    for cmd, fixture_path in commands:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)  # nosec: B603
        assert proc.returncode == 0, proc.stderr.decode("utf-8")
        output = proc.stdout.decode("utf-8")
        expected = fixture_path.read_text(encoding="utf-8")
        assert output == expected, f"Mismatch for {' '.join(cmd)}"
