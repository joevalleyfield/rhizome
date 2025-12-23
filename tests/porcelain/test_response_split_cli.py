from __future__ import annotations

import io
import shutil
import json
import sys
from pathlib import Path

import pytest

from rhizome.event_log import replay_events
from rhizome.porcelain.cli import main
from rhizome.workspace import RHIZOME_ROOT_MARKER, default_event_log_path


def test_projection_response_split_last(tmp_path: Path, monkeypatch, capsys) -> None:
    monkeypatch.chdir(tmp_path)

    response_text = """Intro line.\n\n- item one\n- item two\n\n```python\nprint('hi')\n```\n"""
    monkeypatch.setattr(sys, "stdin", io.StringIO(response_text))
    assert main(["ingest", "response"]) == 0

    assert main(["projection", "response-split", "--last"]) == 0
    output = capsys.readouterr().out
    parts = json.loads(output)

    response_id = list(replay_events(default_event_log_path(tmp_path)))[-1].id
    assert [part["part_type"] for part in parts] == ["prose", "list", "code"]
    assert parts[0]["content"] == "Intro line.\n"
    assert parts[1]["content"] == "- item one\n- item two\n"
    assert parts[2]["content"] == "```python\nprint('hi')\n```\n"
    assert all(part["source_response_id"] == response_id for part in parts)


def test_projection_response_split_refuses_without_root(tmp_path: Path, monkeypatch) -> None:
    shutil.rmtree(tmp_path / RHIZOME_ROOT_MARKER, ignore_errors=True)
    monkeypatch.chdir(tmp_path)

    with pytest.raises(SystemExit, match="refused"):
        main(["projection", "response-split", "--last"])
