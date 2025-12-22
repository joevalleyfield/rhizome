from pathlib import Path
import os
import shutil
import tempfile

from rhizome.porcelain import reload
from rhizome.workspace import LEGACY_ROOT_MARKER, RHIZOME_ROOT_MARKER


def _chunk_event(chunk_id: str, start: int, end: int) -> dict[str, object]:
    return {
        "id": f"evt-{chunk_id}",
        "ts": "2025-01-01T00:00:00Z",
        "type": "chunk_created",
        "actor": "user@example.com",
        "metadata": {"tool": "tui", "version": "0.1.0"},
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


def _touch_root(path: Path) -> None:
    (path / RHIZOME_ROOT_MARKER).mkdir(exist_ok=True)
    ((path / RHIZOME_ROOT_MARKER) / "manifest.json").write_text('{"format": "rhizome-workspace", "version": 1}\n', encoding="utf-8")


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


def test_emit_and_recompute_success(tmp_path: Path):
    _touch_root(tmp_path)
    log_path = tmp_path / "events.jsonl"
    batch = [_chunk_event("a", 0, 5)]

    result = reload.emit_and_recompute(log_path, batch, preview=True)
    assert result["status"] == "ok"
    assert result["preview"] is True

    result_apply = reload.emit_and_recompute(log_path, batch, preview=False)
    assert result_apply["status"] == "ok"
    assert log_path.exists()


def test_emit_and_recompute_failure(tmp_path: Path):
    _touch_root(tmp_path)
    log_path = tmp_path / "events.jsonl"
    quarantine = tmp_path / "quarantine.jsonl"
    batch = [
        _chunk_event("a", 0, 5),
        _chunk_event("b", 3, 6),  # overlap same role
    ]

    result = reload.emit_and_recompute(log_path, batch, preview=False, quarantine=quarantine)
    assert result["status"] == "error"
    assert not log_path.exists()
    assert quarantine.exists()


def test_emit_and_recompute_rejects_disallowed_tool(tmp_path: Path):
    _touch_root(tmp_path)
    log_path = tmp_path / "events.jsonl"
    quarantine = tmp_path / "quarantine.jsonl"
    batch = [_chunk_event("a", 0, 5)]

    result = reload.emit_and_recompute(
        log_path,
        batch,
        preview=False,
        quarantine=quarantine,
        allowed_tools=["other-tool"],
    )

    assert result["status"] == "error"
    assert not log_path.exists()
    assert quarantine.exists()


def test_emit_and_recompute_refuses_without_root(tmp_path: Path):
    _clear_temp_markers(tmp_path)
    log_path = tmp_path / "events.jsonl"
    batch = [_chunk_event("a", 0, 5)]

    result = reload.emit_and_recompute(log_path, batch, preview=True)

    assert result["status"] == "refused"
    assert result["reason"] == "no_rhizome_root"
