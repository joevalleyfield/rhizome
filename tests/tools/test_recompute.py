import json
import os
import shutil
import tempfile
from pathlib import Path

import pytest

from rhizome.tools import recompute
from rhizome.event_log import replay_events
from rhizome.workspace import LEGACY_ROOT_MARKER, RHIZOME_ROOT_MARKER


def _chunk_event(chunk_id: str, start: int, end: int, role_kind: str = "section") -> dict[str, object]:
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
                "semantic_role": {"kind": role_kind, "scope": "markdown"},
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


def _touch_root(tmp_path: Path) -> None:
    (tmp_path / RHIZOME_ROOT_MARKER).mkdir(exist_ok=True)
    ((tmp_path / RHIZOME_ROOT_MARKER) / "manifest.json").write_text('{"format": "rhizome-workspace", "version": 1}\n', encoding="utf-8")


def _clear_temp_markers(path: Path) -> None:
    base = Path(tempfile.gettempdir()).resolve()
    for parent in [path, *path.parents]:
        try:
            resolved = parent.resolve()
        except FileNotFoundError:
            resolved = parent
        if resolved == base or base in resolved.parents:
            for marker_name in (RHIZOME_ROOT_MARKER, LEGACY_ROOT_MARKER):
                marker = resolved / marker_name
                if not marker.exists():
                    continue
                if marker.is_file():
                    try:
                        os.chmod(marker, 0o600)
                        marker.unlink()
                    except OSError:
                        pass
                    continue
                def _onerror(func, target, _exc):
                    try:
                        os.chmod(target, 0o700)
                        func(target)
                    except OSError:
                        pass

                shutil.rmtree(marker, onerror=_onerror)
        if resolved == base:
            break


def test_recompute_preview_valid_batch(tmp_path: Path):
    _touch_root(tmp_path)
    log_path = tmp_path / "events.jsonl"
    batch = [_chunk_event("a", 0, 5)]

    result = recompute.apply_batch(log_path, batch, preview=True)

    assert result["status"] == "ok"
    assert result["preview"] is True
    assert "snapshot_id" in result
    # preview should not persist to disk
    assert not log_path.exists()


def test_recompute_rejects_invalid_overlap(tmp_path: Path):
    _touch_root(tmp_path)
    log_path = tmp_path / "events.jsonl"
    batch = [
        _chunk_event("a", 0, 5, role_kind="section"),
        _chunk_event("b", 3, 6, role_kind="section"),  # overlaps with same role
    ]

    result = recompute.apply_batch(log_path, batch, preview=True)

    assert result["status"] == "error"
    assert result["event_id"] == "evt-b"
    assert "overlapping" in result["error"]
    assert not log_path.exists()


def test_recompute_persists_on_success(tmp_path: Path):
    _touch_root(tmp_path)
    log_path = tmp_path / "events.jsonl"
    batch = [
        _chunk_event("a", 0, 5, role_kind="section"),
        _chunk_event("b", 5, 10, role_kind="section"),
    ]

    result = recompute.apply_batch(log_path, batch, preview=False)

    assert result["status"] == "ok"
    assert result["preview"] is False
    # log should now contain the applied events with hashes
    events = list(replay_events(log_path))
    assert len(events) == 2
    assert all(evt.hash for evt in events)


def test_recompute_requires_provenance(tmp_path: Path):
    _touch_root(tmp_path)
    log_path = tmp_path / "events.jsonl"
    missing_prov = _chunk_event("a", 0, 5)
    missing_prov.pop("actor")
    missing_prov.pop("metadata")

    result = recompute.apply_batch(log_path, [missing_prov], preview=True, quarantine=tmp_path / "quarantine.jsonl")

    assert result["status"] == "error"
    assert "provenance" in result["error"]
    assert not log_path.exists()
    quarantine = tmp_path / "quarantine.jsonl"
    assert quarantine.exists()
    data = [json.loads(line) for line in quarantine.read_text(encoding="utf-8").splitlines()]
    assert data and data[0]["event"]["id"] == "evt-a"


def test_recompute_refuses_without_root(tmp_path: Path):
    _clear_temp_markers(tmp_path)
    log_path = tmp_path / "events.jsonl"
    batch = [_chunk_event("a", 0, 5)]

    result = recompute.apply_batch(log_path, batch, preview=True)

    assert result["status"] == "refused"
    assert result["reason"] == "no_rhizome_root"
