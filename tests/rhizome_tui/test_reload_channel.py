import json
from pathlib import Path

import pytest

from rhizome_tui.app import RhizomeTuiApp
from rhizome.tools.chunker import Chunk


def _make_event(chunk_id: str, start: int, end: int) -> dict[str, object]:
    return {
        "id": f"evt-{chunk_id}",
        "ts": "2025-01-01T00:00:00Z",
        "type": "chunk_created",
        "actor": "alice@example.com",
        "metadata": {"tool": "tui", "version": "0.0.1"},
        "payload": {
            "doc_identity": "doc.md",
            "projection_origin": "markdown",
            "chunk": {
                "chunk_id": chunk_id,
                "start": start,
                "end": end,
                "text": "text",
                "semantic_role": {"kind": "section", "scope": "markdown"},
                "reasons": [
                    {
                        "reason_kind": "symbol",
                        "source": "lsp",
                        "rule_id": "Section",
                        "range": {"start": start, "end": end},
                    }
                ],
            },
        },
    }


@pytest.mark.functional
def test_reload_channel_triggers_refresh(monkeypatch, tmp_path: Path) -> None:
    """External write to reload channel should trigger refresh when polled."""

    log_path = tmp_path / "events.jsonl"
    channel = tmp_path / "reloads.jsonl"
    channel.write_text("", encoding="utf-8")
    monkeypatch.setenv("RHTUI_RELOAD_CHANNEL", str(channel))
    app = RhizomeTuiApp(log_path=log_path)  # type: ignore[call-arg]

    refresh_calls = {"count": 0}

    def fake_refresh(*args, **kwargs):
        refresh_calls["count"] += 1

    monkeypatch.setattr(app, "_refresh_graph", fake_refresh)

    # simulate external client writing to channel
    record = {
        "doc_identity": "doc.md",
        "projection_origin": "markdown",
        "snapshot_id": "snap-123",
        "canonical_version": "v0",
        "preview": False,
    }
    channel.write_text(json.dumps(record) + "\n", encoding="utf-8")

    async def interact() -> None:
        async with app.run_test() as pilot:
            await pilot.pause(None)
            # trigger poll manually
            app._poll_reload_channel()
            await pilot.pause(None)

    import asyncio

    asyncio.run(interact())
    # One refresh on mount, one on channel poll.
    assert refresh_calls["count"] == 2
    assert app.frame.snapshot_id == "snap-123"


def test_recompute_debounce_env(monkeypatch, tmp_path: Path) -> None:
    """Gate should pick up debounce from environment."""

    monkeypatch.setenv("RHTUI_RECOMPUTE_DEBOUNCE_MS", "75")
    app = RhizomeTuiApp(log_path=tmp_path / "events.jsonl")  # type: ignore[call-arg]
    assert app.recompute_gate
    assert app.recompute_gate.debounce_ms == 75
