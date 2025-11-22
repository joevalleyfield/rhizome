from __future__ import annotations

import json
from pathlib import Path

import pytest

from rhizome.porcelain.cli import main


def run_cli(tmp_path: Path, argv: list[str], capsys, monkeypatch) -> str:
    """Invoke the porcelain CLI in a temporary workspace and return stdout."""
    monkeypatch.chdir(tmp_path)
    rc = main(argv)
    captured = capsys.readouterr()
    assert rc == 0, f"CLI exited {rc} for argv={argv} stderr={captured.err}"
    return captured.out


@pytest.mark.parametrize("format_flag", ["text", "dot"])
def test_happy_path_cli(tmp_path: Path, capsys, monkeypatch, format_flag: str) -> None:
    notes_dir = tmp_path / "notes"
    notes_dir.mkdir(parents=True)
    note_path = notes_dir / "comment.md"
    note_path.write_text("Annotated via porcelain\n", encoding="utf-8")

    run_cli(tmp_path, ["new", "definition", "story"], capsys, monkeypatch)
    run_cli(tmp_path, ["new", "definition", "mechanic"], capsys, monkeypatch)
    run_cli(tmp_path, ["link", "story", "uses", "mechanic"], capsys, monkeypatch)
    run_cli(tmp_path, ["annotate", "story", "--md", str(note_path)], capsys, monkeypatch)
    run_cli(
        tmp_path,
        ["snapshot", "save", "--log", "events.jsonl", "--out", "snapshot.json"],
        capsys,
        monkeypatch,
    )
    output = run_cli(
        tmp_path,
        ["graph", "view", "--snapshot", "snapshot.json", "--format", format_flag],
        capsys,
        monkeypatch,
    )

    log_path = tmp_path / "events.jsonl"
    assert log_path.exists()
    events = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
    assert any(ev.get("type") == "node_created" and ev["payload"]["node"].get("name") == "story" for ev in events)
    assert any(
        ev.get("type") == "edge_created"
        and ev["payload"]["edge"].get("role") == "uses"
        for ev in events
    )

    snapshot = json.loads((tmp_path / "snapshot.json").read_text(encoding="utf-8"))
    names = {node.get("name") for node in snapshot.get("nodes", {}).values() if "name" in node}
    assert {"story", "mechanic"}.issubset(names)
    assert "story" in output
    assert "mechanic" in output


def test_instance_requires_definition(tmp_path: Path, capsys, monkeypatch) -> None:
    with pytest.raises(SystemExit):
        run_cli(tmp_path, ["new", "instance", "child"], capsys, monkeypatch)


def test_instance_links_to_definition(tmp_path: Path, capsys, monkeypatch) -> None:
    run_cli(tmp_path, ["new", "definition", "parent"], capsys, monkeypatch)
    run_cli(tmp_path, ["new", "instance", "child", "--of", "parent"], capsys, monkeypatch)

    nodes_path = tmp_path / "nodes"
    instance = next(p for p in nodes_path.glob("*.yaml") if "child" in p.name)
    content = instance.read_text(encoding="utf-8")
    assert "instance_of" in content
