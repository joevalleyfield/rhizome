from __future__ import annotations

import json
from pathlib import Path

from rhizome.porcelain.cli import main
from rhizome.workspace import default_event_log_path


def _run_cli(tmp_path: Path, argv: list[str], monkeypatch) -> int:
    monkeypatch.chdir(tmp_path)
    return main(argv)


def _events_from_log(tmp_path: Path) -> list[dict]:
    log_path = default_event_log_path(tmp_path)
    return [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]


def test_import_conversation_markdown(tmp_path: Path, monkeypatch) -> None:
    data_path = Path(__file__).resolve().parents[1] / "data" / "transcript" / "cliptools_sample.md"
    assert _run_cli(tmp_path, ["import", "conversation", str(data_path)], monkeypatch) == 0

    events = _events_from_log(tmp_path)
    assert any(event.get("type") == "append_message" for event in events)


def test_import_conversation_json(tmp_path: Path, monkeypatch) -> None:
    data_path = Path(__file__).resolve().parents[1] / "data" / "conversation" / "openai_minimal.json"
    assert _run_cli(tmp_path, ["import", "conversation", str(data_path)], monkeypatch) == 0

    events = _events_from_log(tmp_path)
    assert any(event.get("type") == "append_message" for event in events)


def test_import_conversation_openai_bundle(tmp_path: Path, monkeypatch, capsys) -> None:
    data_path = Path(__file__).resolve().parents[1] / "data" / "conversation" / "openai_bundle.json"
    assert _run_cli(tmp_path, ["import", "conversation", str(data_path)], monkeypatch) == 0

    captured = capsys.readouterr()
    assert "diagnostic: detected OpenAI export with 2 conversations; importing individually" in captured.err

    events = _events_from_log(tmp_path)
    assert len(events) == 4
