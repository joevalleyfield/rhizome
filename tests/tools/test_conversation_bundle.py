from __future__ import annotations

from pathlib import Path

from rhizome.tools import conversation_bundle


def test_conversation_bundle_events_apply_with_provenance(monkeypatch, tmp_path: Path, capsys) -> None:
    log_path = tmp_path / "events.jsonl"
    calls: list[dict] = []

    def fake_apply(log: Path, events: list[dict], preview: bool = False) -> dict:
        calls.append({"log": log, "events": events, "preview": preview})
        return {"status": "ok", "applied": len(events)}

    monkeypatch.setattr(conversation_bundle, "apply_batch", fake_apply)

    transcript = "You:\nHello\n\nAssistant:\nHi there\n"
    md_path = tmp_path / "transcript.md"
    md_path.write_text(transcript, encoding="utf-8")

    exit_code = conversation_bundle.main(
        [
            "--md",
            str(md_path),
            "--out",
            str(log_path),
            "--mode",
            "events",
            "--actor",
            "tester",
        ]
    )

    captured = capsys.readouterr()
    assert exit_code == 0
    assert calls, "conversation bundle must call apply_batch for events mode"
    call = calls[0]
    assert call["log"] == log_path
    assert call["preview"] is False
    events = call["events"]
    assert all(evt.get("actor") == "tester" for evt in events)
    assert all(evt.get("metadata", {}).get("tool") == conversation_bundle.TOOL_NAME for evt in events)
    assert all(evt.get("metadata", {}).get("version") == conversation_bundle.TOOL_VERSION for evt in events)
    assert "status" in captured.out
