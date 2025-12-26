from pathlib import Path
import shutil

from rhizome.tools import notebook_bridge
from rhizome.workspace import RHIZOME_ROOT_MARKER, write_default_workspace_configuration


def test_load_session_builds_cells(tmp_path: Path):
    data = {
        "name": "Example Notebook",
        "cells": [
            {"cell_type": "markdown", "source": ["# Title\n"], "metadata": {"id": "m1"}},
            {"cell_type": "code", "source": "print('hi')"},
        ],
    }
    in_path = tmp_path / "example.ipynb"
    in_path.write_text(__import__("json").dumps(data), encoding="utf-8")

    session = notebook_bridge._load_session(in_path, session_id=None)

    assert session.id == "example"
    assert session.name == "Example Notebook"
    assert [cell.id for cell in session.cells] == ["m1", session.cells[1].id]
    assert session.cells[0].cell_type == "markdown"
    assert session.cells[0].source.startswith("# Title")


def test_bridge_sessions_appends_events(tmp_path: Path):
    (tmp_path / RHIZOME_ROOT_MARKER).mkdir(exist_ok=True)
    ((tmp_path / RHIZOME_ROOT_MARKER) / "manifest.json").write_text('{"format": "rhizome-workspace", "version": 1}\n', encoding="utf-8")
    write_default_workspace_configuration(tmp_path)
    in_path = tmp_path / "nb.json"
    in_path.write_text(
        __import__("json").dumps({"cells": [{"id": "c1", "cell_type": "code", "source": "x=1"}, {"id": "c3", "cell_type": "markdown", "source": "note"}]}),
        encoding="utf-8",
    )
    prev_path = tmp_path / "nb_prev.json"
    prev_path.write_text(
        __import__("json").dumps({"cells": [{"id": "c1", "cell_type": "code", "source": "old"}, {"id": "c2", "cell_type": "code", "source": "stay"}]}),
        encoding="utf-8",
    )
    log_path = tmp_path / "events.jsonl"

    previous = notebook_bridge._load_session(prev_path, session_id="s1")
    current = notebook_bridge._load_session(in_path, session_id="s1")

    # Seed log with the prior session so updates have a base.
    seed_result, seed_events = notebook_bridge._bridge_sessions(current=previous, previous=None, actor="tester", log=log_path)
    assert seed_result["status"] == "ok"
    assert seed_result["applied"] == len(seed_events)

    result, written = notebook_bridge._bridge_sessions(current, previous, actor="tester", log=log_path)

    assert result["status"] == "ok"
    assert result["applied"] == 5  # update (c1), create (c3), delete (c2), reference edge, sequence edge
    assert log_path.exists()
    # Written entries should carry the actor and provenance metadata
    assert all(ev["actor"] == "tester" for ev in written)
    assert all(ev.get("metadata", {}).get("tool") == "notebook_bridge" for ev in written)
    assert all(ev.get("metadata", {}).get("version") for ev in written)
