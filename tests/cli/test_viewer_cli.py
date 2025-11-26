from __future__ import annotations

import subprocess
from pathlib import Path
from typing import List, Tuple


def test_viewer_cli_outputs_graph_and_events() -> None:
    log_path = Path("tests/data/events/simple_flow.jsonl")

    graph_proc = subprocess.run(  # nosec: B603
        [
            "python",
            "-m",
            "rhizome.tools.viewer",
            "graph",
            "--log",
            str(log_path),
            "--format",
            "text",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    assert graph_proc.returncode == 0, graph_proc.stderr.decode("utf-8")
    graph_out = graph_proc.stdout.decode("utf-8")
    assert "Nodes (3):" in graph_out
    assert "Edges (2):" in graph_out

    events_proc = subprocess.run(  # nosec: B603
        [
            "python",
            "-m",
            "rhizome.tools.viewer",
            "events",
            "--log",
            str(log_path),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    assert events_proc.returncode == 0, events_proc.stderr.decode("utf-8")
    events_out = events_proc.stdout.decode("utf-8")
    assert events_out.startswith("Events (5):")


def test_viewer_cli_outputs_json_and_errors_when_missing_graph_source() -> None:
    log_path = Path("tests/data/events/simple_flow.jsonl")
    bundle_path = Path("tests/data/bundles/simple_flow_subset.yaml")

    graph_proc = subprocess.run(  # nosec: B603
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
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    assert graph_proc.returncode == 0, graph_proc.stderr.decode("utf-8")
    graph_out = graph_proc.stdout.decode("utf-8")
    assert '"nodes"' in graph_out
    assert '"edges"' in graph_out

    events_proc = subprocess.run(  # nosec: B603
        [
            "python",
            "-m",
            "rhizome.tools.viewer",
            "events",
            "--log",
            str(log_path),
            "--format",
            "json",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    assert events_proc.returncode == 0, events_proc.stderr.decode("utf-8")
    events_out = events_proc.stdout.decode("utf-8")
    assert events_out.startswith("[")
    assert '"node_created"' in events_out

    bundle_proc = subprocess.run(  # nosec: B603
        [
            "python",
            "-m",
            "rhizome.tools.viewer",
            "bundle",
            "--bundle",
            str(bundle_path),
            "--format",
            "json",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    assert bundle_proc.returncode != 0
    err = bundle_proc.stderr.decode("utf-8")
    assert "requires --log or --snapshot" in err


def test_viewer_cli_matches_golden_outputs() -> None:
    log_path = Path("tests/data/events/simple_flow.jsonl")
    bundle_path = Path("tests/data/bundles/simple_flow_subset.yaml")
    fixture_dir = Path("tests/data/viewer")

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
                "events",
                "--log",
                str(log_path),
                "--format",
                "text",
            ],
            fixture_dir / "events_text.txt",
        ),
        (
            [
                "python",
                "-m",
                "rhizome.tools.viewer",
                "events",
                "--log",
                str(log_path),
                "--format",
                "json",
            ],
            fixture_dir / "events.json",
        ),
        (
            [
                "python",
                "-m",
                "rhizome.tools.viewer",
                "bundle",
                "--bundle",
                str(bundle_path),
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
                str(bundle_path),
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
                str(bundle_path),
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
