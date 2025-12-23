from __future__ import annotations

import io
import shutil
import json
import sys
from pathlib import Path

import pytest

from rhizome.graph import BackboneGraph, reduce_events
from rhizome.porcelain.cli import main
from rhizome.snapshot import snapshot_dict
from rhizome.canonical_snapshot import snapshot_identity
from rhizome.event_log import replay_events
from rhizome.workspace import RHIZOME_ROOT_MARKER, default_event_log_path


def _read_log(log_path: Path) -> list[dict]:
    return [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]


def test_ingest_prompt_captures_stdin(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    content = "hello\nworld\n"
    monkeypatch.setattr(sys, "stdin", io.StringIO(content))

    rc = main(["ingest", "prompt"])
    assert rc == 0

    events = _read_log(default_event_log_path(tmp_path))
    assert len(events) == 1
    event = events[0]
    assert event["type"] == "prompt_captured"
    assert event["payload"]["content"] == content
    assert event["metadata"]["tool"] == "ChatGPT"


def test_ingest_advances_head_and_rewind_is_noop(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)

    monkeypatch.setattr(sys, "stdin", io.StringIO("prompt text"))
    assert main(["ingest", "prompt"]) == 0

    monkeypatch.setattr(sys, "stdin", io.StringIO("response text"))
    assert main(["ingest", "response"]) == 0

    events = _read_log(default_event_log_path(tmp_path))
    assert len(events) == 2
    assert events[0]["prev"] is None
    assert events[1]["prev"] == events[0]["hash"]

    log_path = default_event_log_path(tmp_path)
    all_entries = list(replay_events(log_path))
    full_graph = reduce_events(BackboneGraph(), all_entries)
    rewind_graph = reduce_events(BackboneGraph(), all_entries[:-1])

    assert snapshot_identity(snapshot_dict(full_graph)) == snapshot_identity(snapshot_dict(rewind_graph))


def test_ingest_refuses_without_root(tmp_path: Path, monkeypatch) -> None:
    shutil.rmtree(tmp_path / RHIZOME_ROOT_MARKER, ignore_errors=True)
    monkeypatch.chdir(tmp_path)
    sentinel = io.StringIO("prompt text")

    def _read_fail(*_args: object, **_kwargs: object) -> str:
        raise AssertionError("stdin read should not happen before workspace refusal")

    sentinel.read = _read_fail  # type: ignore[assignment]
    monkeypatch.setattr(sys, "stdin", sentinel)

    with pytest.raises(SystemExit, match=RHIZOME_ROOT_MARKER):
        main(["ingest", "prompt"])
