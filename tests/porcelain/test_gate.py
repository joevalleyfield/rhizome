from pathlib import Path
import shutil
from typing import Dict, List
import time

from rhizome.porcelain.gate import RecomputeGate
from rhizome.workspace import RHIZOME_ROOT_MARKER, write_default_workspace_configuration
from rhizome.event_log import replay_events


def _chunk_event(chunk_id: str, start: int, end: int) -> Dict[str, object]:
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


def _touch_root(path: Path) -> None:
    (path / RHIZOME_ROOT_MARKER).mkdir(exist_ok=True)
    ((path / RHIZOME_ROOT_MARKER) / "manifest.json").write_text('{"format": "rhizome-workspace", "version": 1}\n', encoding="utf-8")
    write_default_workspace_configuration(path)


def test_preview_then_apply_single_recompute(tmp_path: Path) -> None:
    _touch_root(tmp_path)
    log_path = tmp_path / "events.jsonl"
    reload_signals: List[Dict[str, object]] = []
    gate = RecomputeGate(log_path, debounce_ms=0, on_reload=reload_signals.append)

    preview_result = gate.submit(
        "doc.md",
        "markdown",
        [_chunk_event("a", 0, 5), _chunk_event("b", 5, 10)],
        preview=True,
    )
    assert preview_result["status"] == "ok"
    assert preview_result["preview"] is True
    assert reload_signals and reload_signals[-1]["preview"] is True

    apply_result = gate.submit(
        "doc.md",
        "markdown",
        [_chunk_event("a", 0, 5), _chunk_event("b", 5, 10)],
        preview=False,
    )
    assert apply_result["status"] == "ok"
    assert apply_result["preview"] is False
    assert reload_signals[-1]["preview"] is False
    assert reload_signals[-1]["snapshot_id"] == apply_result["snapshot_id"]


def test_cross_client_reload_signal(tmp_path: Path) -> None:
    _touch_root(tmp_path)
    log_path = tmp_path / "events.jsonl"
    reload_signals: List[Dict[str, object]] = []
    gate = RecomputeGate(log_path, debounce_ms=0, on_reload=reload_signals.append)

    result = gate.submit(
        "doc.md",
        "markdown",
        [_chunk_event("a", 0, 5)],
        preview=False,
    )
    assert result["status"] == "ok"
    assert reload_signals
    signal = reload_signals[-1]
    assert signal["doc_identity"] == "doc.md"
    assert signal["projection_origin"] == "markdown"
    assert signal["snapshot_id"] == result["snapshot_id"]
    assert signal["preview"] is False


def test_debounce_coalesces_batches(tmp_path: Path) -> None:
    _touch_root(tmp_path)
    log_path = tmp_path / "events.jsonl"
    gate = RecomputeGate(log_path, debounce_ms=20)

    gate.submit("doc.md", "markdown", [_chunk_event("a", 0, 5)], preview=False)
    gate.submit("doc.md", "markdown", [_chunk_event("b", 5, 10)], preview=False)
    time.sleep(0.05)

    events = list(replay_events(log_path))
    assert [evt.id for evt in events] == ["evt-a", "evt-b"]


def test_reload_signal_written_to_channel(tmp_path: Path) -> None:
    _touch_root(tmp_path)
    log_path = tmp_path / "events.jsonl"
    channel = tmp_path / "reloads.jsonl"
    gate = RecomputeGate(log_path, debounce_ms=0, reload_channel=channel)

    gate.submit("doc.md", "markdown", [_chunk_event("a", 0, 5)], preview=False)

    lines = channel.read_text(encoding="utf-8").splitlines()
    assert lines, "reload channel is empty"
    payload = lines[-1]
    assert "snapshot_id" in payload
    assert "doc.md" in payload
