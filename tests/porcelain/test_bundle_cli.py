from __future__ import annotations

import json
from pathlib import Path

from rhizome.porcelain.cli import main


def run_cli(tmp_path: Path, argv: list[str]) -> None:
    import os

    prev_cwd = Path.cwd()
    os.chdir(tmp_path)
    try:
        rc = main(argv)
        assert rc == 0
    finally:
        os.chdir(prev_cwd)


def test_bundle_sublog(tmp_path: Path) -> None:
    notes_dir = tmp_path / "notes"
    notes_dir.mkdir(parents=True)
    note_path = notes_dir / "comment.md"
    note_path.write_text("Bundle note\n", encoding="utf-8")

    run_cli(tmp_path, ["new", "definition", "story"])
    run_cli(tmp_path, ["new", "definition", "mechanic"])
    run_cli(tmp_path, ["link", "story", "uses", "mechanic"])
    run_cli(tmp_path, ["annotate", "story", "--md", str(note_path)])

    bundle_path = tmp_path / "bundle.yaml"
    bundle_path.write_text(
        "\n".join(
            [
                "id: demo-bundle",
                "name: story-and-mechanic",
                "nodes:",
                "  - story",
                "  - mechanic",
                "edges: []",
                "events: []",
                "metadata: {}",
            ]
        ),
        encoding="utf-8",
    )

    sublog_path = tmp_path / "sublog.jsonl"
    run_cli(tmp_path, ["bundle", "sublog", "--bundle", str(bundle_path), "--log", "events.jsonl", "--out", str(sublog_path)])

    lines = sublog_path.read_text(encoding="utf-8").splitlines()
    assert lines
    events = [json.loads(line) for line in lines]
    node_names = [ev["payload"]["node"]["name"] for ev in events if ev.get("type") == "node_created"]
    assert "story" in node_names and "mechanic" in node_names
