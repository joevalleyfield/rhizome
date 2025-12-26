from __future__ import annotations

from pathlib import Path
import shutil

from rhizome.tools import notebook_bridge
from rhizome.workspace import RHIZOME_ROOT_MARKER, write_default_workspace_configuration


def test_notebook_bridge_applies_with_provenance(monkeypatch, tmp_path: Path) -> None:
    (tmp_path / RHIZOME_ROOT_MARKER).mkdir(exist_ok=True)
    ((tmp_path / RHIZOME_ROOT_MARKER) / "manifest.json").write_text('{"format": "rhizome-workspace", "version": 1}\n', encoding="utf-8")
    write_default_workspace_configuration(tmp_path)
    log_path = tmp_path / "events.jsonl"
    events_seen: list[dict] = []

    def fake_apply(log: Path, events: list[dict], preview: bool = False) -> dict:
        events_seen.extend(events)
        return {"status": "ok", "applied": len(events)}

    monkeypatch.setattr(notebook_bridge, "apply_batch", fake_apply)

    nb_json = {
        "name": "Demo Notebook",
        "cells": [
            {"cell_type": "code", "source": "print('a')"},
            {"cell_type": "markdown", "source": "# Title"},
        ],
    }
    nb_path = tmp_path / "demo.json"
    nb_path.write_text(notebook_bridge.json.dumps(nb_json), encoding="utf-8")

    current = notebook_bridge._load_session(nb_path, session_id=None)
    result, _ = notebook_bridge._bridge_sessions(current, previous=None, actor="tester", log=log_path)

    assert result["status"] == "ok"
    assert events_seen, "notebook bridge must emit events"
    assert all(evt.get("metadata", {}).get("tool") == notebook_bridge.TOOL_NAME for evt in events_seen)
    assert all(evt.get("metadata", {}).get("version") == notebook_bridge.TOOL_VERSION for evt in events_seen)
    assert all(evt.get("actor") == "tester" for evt in events_seen)
    assert log_path.name == "events.jsonl"
