from __future__ import annotations

import json
import os
from pathlib import Path

import pytest
import yaml

from rhizome.porcelain.cli import main
from rhizome.workspace import default_event_log_path


def run_cli(tmp_path: Path, argv: list[str], capsys, monkeypatch) -> int:
    """Invoke the porcelain CLI in a temporary workspace and return the exit code."""
    monkeypatch.chdir(tmp_path)
    rc = main(argv)
    return rc


@pytest.mark.parametrize("format_flag", ["text", "dot"])
def test_happy_path_cli(tmp_path: Path, capsys, monkeypatch, format_flag: str) -> None:
    md_path = tmp_path / "story.md"
    md_path.write_text("# story\n\n[mechanic](#mechanic)\n\n# mechanic\n", encoding="utf-8")

    assert run_cli(tmp_path, ["bundle", "accept", "--from-md", str(md_path), "--apply"], capsys, monkeypatch) == 0
    assert run_cli(
        tmp_path,
        ["snapshot", "save", "--log", ".rhizome/events/events.jsonl", "--out", "snapshot.json"],
        capsys,
        monkeypatch,
    ) == 0
    rc = run_cli(
        tmp_path,
        ["graph", "view", "--snapshot", "snapshot.json", "--format", format_flag],
        capsys,
        monkeypatch,
    ) 
    assert rc == 0

    log_path = default_event_log_path(tmp_path)
    assert log_path.exists()
    events = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
    assert any(ev.get("type") == "node_created" and ev["payload"]["node"].get("name") == "story" for ev in events)
    assert any(
        ev.get("type") == "edge_created"
        and ev["payload"]["edge"].get("role") == "link"
        for ev in events
    )

    snapshot = json.loads((tmp_path / "snapshot.json").read_text(encoding="utf-8"))
    names = {node.get("name") for node in snapshot.get("nodes", {}).values() if "name" in node}
    assert {"story", "mechanic"}.issubset(names)
    captured = capsys.readouterr()
    assert "story" in captured.out
    assert "mechanic" in captured.out


def test_name_resolution_is_case_insensitive(tmp_path: Path, capsys, monkeypatch) -> None:
    md_path = tmp_path / "story.md"
    md_path.write_text("# Story\n\n# Other\n", encoding="utf-8")
    assert run_cli(tmp_path, ["bundle", "accept", "--from-md", str(md_path), "--apply"], capsys, monkeypatch) == 0
    rc = run_cli(tmp_path, ["--allow-prefix", "link", "story", "uses", "Other"], capsys, monkeypatch)
    assert rc == 0
    captured = capsys.readouterr()
    assert "story" in captured.out.lower()


def test_name_resolution_id_prefix(tmp_path: Path, capsys, monkeypatch) -> None:
    md_path = tmp_path / "alpha.md"
    md_path.write_text("# alpha\n", encoding="utf-8")
    assert run_cli(tmp_path, ["bundle", "accept", "--from-md", str(md_path), "--apply"], capsys, monkeypatch) == 0
    nodes_dir = tmp_path / "nodes"
    node_file = next(nodes_dir.glob("alpha.meta.yaml"))
    node_content = yaml.safe_load(node_file.read_text(encoding="utf-8"))
    node_id = node_content.get("id") if isinstance(node_content, dict) else None
    assert node_id
    short = str(node_id).split("-")[0]

    def mock_system(cmd):
        return 0

    monkeypatch.setattr(os, "system", mock_system)
    rc = run_cli(tmp_path, ["--allow-prefix", "edit", short], capsys, monkeypatch)
    assert rc == 0


def test_name_resolution_ambiguous(tmp_path: Path, capsys, monkeypatch) -> None:
    md_path = tmp_path / "alpha.md"
    md_path.write_text("# alpha\n\n# alphabet\n", encoding="utf-8")
    assert run_cli(tmp_path, ["bundle", "accept", "--from-md", str(md_path), "--apply"], capsys, monkeypatch) == 0
    with pytest.raises(SystemExit):
        run_cli(tmp_path, ["--allow-prefix", "link", "a", "uses", "alphabet"], capsys, monkeypatch)


def test_unknown_node_errors(tmp_path: Path, capsys, monkeypatch) -> None:
    with pytest.raises(SystemExit):
        run_cli(tmp_path, ["link", "missing", "uses", "other"], capsys, monkeypatch)
    with pytest.raises(SystemExit):
        run_cli(tmp_path, ["edit", "missing"], capsys, monkeypatch)


def test_edit_from_body_emits_update(tmp_path: Path, capsys, monkeypatch) -> None:
    md_path = tmp_path / "story.md"
    md_path.write_text("# story\n", encoding="utf-8")
    assert run_cli(tmp_path, ["bundle", "accept", "--from-md", str(md_path), "--apply"], capsys, monkeypatch) == 0
    body_path = tmp_path / "new_body.md"
    body_path.write_text("Updated content\n", encoding="utf-8")
    rc = run_cli(tmp_path, ["edit", "story", "--from-body", str(body_path)], capsys, monkeypatch)
    assert rc == 0

    log_path = default_event_log_path(tmp_path)
    events = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
    assert any(ev.get("type") == "node_updated" for ev in events)

    content_path = next((tmp_path / "nodes").glob("story.content.*"))
    assert "Updated content" in content_path.read_text(encoding="utf-8")


def test_edit_from_body_missing_file(tmp_path: Path, capsys, monkeypatch) -> None:
    md_path = tmp_path / "story.md"
    md_path.write_text("# story\n", encoding="utf-8")
    assert run_cli(tmp_path, ["bundle", "accept", "--from-md", str(md_path), "--apply"], capsys, monkeypatch) == 0
    missing = tmp_path / "nope.md"
    with pytest.raises(SystemExit):
        run_cli(tmp_path, ["edit", "story", "--from-body", str(missing)], capsys, monkeypatch)


def test_edit_from_body_permission_error(tmp_path: Path, capsys, monkeypatch) -> None:
    md_path = tmp_path / "story.md"
    md_path.write_text("# story\n", encoding="utf-8")
    assert run_cli(tmp_path, ["bundle", "accept", "--from-md", str(md_path), "--apply"], capsys, monkeypatch) == 0
    body_path = tmp_path / "new_body.md"
    body_path.write_text("Updated content\n", encoding="utf-8")
    node_path = next((tmp_path / "nodes").glob("story.meta.yaml"))
    node_path.chmod(0o400)
    try:
        with pytest.raises(SystemExit):
            run_cli(tmp_path, ["edit", "story", "--from-body", str(body_path)], capsys, monkeypatch)
    finally:
        node_path.chmod(0o600)


def test_link_prevents_cycles(tmp_path: Path, capsys, monkeypatch) -> None:
    md_path = tmp_path / "nodes.md"
    md_path.write_text("# a\n\n[b](#b)\n\n# b\n", encoding="utf-8")
    assert run_cli(tmp_path, ["bundle", "accept", "--from-md", str(md_path), "--apply"], capsys, monkeypatch) == 0
    assert run_cli(tmp_path, ["link", "a", "uses", "b"], capsys, monkeypatch) == 0

    with pytest.raises(SystemExit):
        run_cli(tmp_path, ["link", "b", "uses", "a"], capsys, monkeypatch)


def test_link_prevents_duplicate_edges(tmp_path: Path, capsys, monkeypatch) -> None:
    md_path = tmp_path / "nodes.md"
    md_path.write_text("# a\n\n[b](#b)\n\n# b\n", encoding="utf-8")
    assert run_cli(tmp_path, ["bundle", "accept", "--from-md", str(md_path), "--apply"], capsys, monkeypatch) == 0
    
    assert run_cli(tmp_path, ["link", "a", "uses", "b"], capsys, monkeypatch) == 0
    with pytest.raises(SystemExit):
        run_cli(tmp_path, ["link", "a", "uses", "b"], capsys, monkeypatch)


def test_link_provenance_role_uses_canonical_metadata(tmp_path: Path, capsys, monkeypatch) -> None:
    md_path = tmp_path / "nodes.md"
    md_path.write_text("# source\n\n# target\n", encoding="utf-8")
    assert run_cli(tmp_path, ["bundle", "accept", "--from-md", str(md_path), "--apply"], capsys, monkeypatch) == 0

    assert run_cli(tmp_path, ["link", "source", "derived_from", "target"], capsys, monkeypatch) == 0
    log_path = default_event_log_path(tmp_path)
    events = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
    provenance_edges = [
        ev for ev in events if ev.get("type") == "edge_created" and ev["payload"]["edge"].get("role") == "derived_from"
    ]
    assert provenance_edges, "expected derived_from edge to be emitted"
    meta = provenance_edges[-1]["payload"]["edge"].get("meta", {})
    assert "provenance:porcelain" in meta.get("tags", [])
