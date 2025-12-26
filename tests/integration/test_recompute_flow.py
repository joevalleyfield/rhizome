from pathlib import Path
import shutil

from rhizome.tools import recompute
from rhizome.event_log import replay_events
from rhizome.workspace import RHIZOME_ROOT_MARKER, write_default_workspace_configuration


def _chunk_event(chunk_id: str, start: int, end: int) -> dict[str, object]:
    return {
        "id": f"evt-{chunk_id}",
        "ts": "2025-01-01T00:00:00Z",
        "type": "chunk_created",
        "actor": "user@example.com",
        "metadata": {"tool": "test", "version": "0.0.1"},
        "payload": {
            "doc_identity": "sample.md",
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


def test_recompute_preview_then_apply(tmp_path: Path):
    (tmp_path / RHIZOME_ROOT_MARKER).mkdir(exist_ok=True)
    ((tmp_path / RHIZOME_ROOT_MARKER) / "manifest.json").write_text('{"format": "rhizome-workspace", "version": 1}\n', encoding="utf-8")
    write_default_workspace_configuration(tmp_path)
    log_path = tmp_path / "events.jsonl"
    batch = [_chunk_event("a", 0, 5), _chunk_event("b", 5, 10)]

    preview = recompute.apply_batch(log_path, batch, preview=True)
    assert preview["status"] == "ok"
    assert preview["preview"] is True
    assert not log_path.exists()

    applied = recompute.apply_batch(log_path, batch, preview=False)
    assert applied["status"] == "ok"
    assert applied["preview"] is False
    assert log_path.exists()
    events = list(replay_events(log_path))
    assert len(events) == 2
    assert events[0].hash and events[1].hash


def test_recompute_failure_leaves_log_clean(tmp_path: Path):
    (tmp_path / RHIZOME_ROOT_MARKER).mkdir(exist_ok=True)
    ((tmp_path / RHIZOME_ROOT_MARKER) / "manifest.json").write_text('{"format": "rhizome-workspace", "version": 1}\n', encoding="utf-8")
    write_default_workspace_configuration(tmp_path)
    log_path = tmp_path / "events.jsonl"
    batch = [_chunk_event("a", 0, 5), _chunk_event("b", 3, 6)]  # overlaps same role

    result = recompute.apply_batch(log_path, batch, preview=False, quarantine=tmp_path / "quarantine.jsonl")

    assert result["status"] == "error"
    assert not log_path.exists()
    # quarantine recorded
    quarantine = tmp_path / "quarantine.jsonl"
    assert quarantine.exists()
