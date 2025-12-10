"""JJ-backed snapshot storage helpers.

These helpers provide a minimal, deterministic layout for storing snapshot bytes
keyed by SnapshotId without relying on Git. They target JJ's content-addressed
object store layout but operate on plain files so unit tests remain hermetic.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Optional

DEFAULT_STORE_DIR = Path(".jj") / "snapshots"


class SnapshotStorageError(IOError):
    """Raised when storing or loading snapshot bytes fails."""


def _strip_prefix(snapshot_id: str) -> str:
    """Remove `rh:snap:` prefix if present."""

    return snapshot_id.split(":", 2)[-1] if ":" in snapshot_id else snapshot_id


def _object_path(store_root: Path, snapshot_id: str) -> Path:
    digest = _strip_prefix(snapshot_id)
    # Mimic content-addressed layouts (prefix directory to keep fanout healthy).
    fanout = digest[:2]
    filename = digest[2:]
    return store_root / fanout / filename


def store_snapshot_bytes(snapshot_id: str, data_bytes: bytes, store_root: Optional[Path] = None) -> None:
    """Persist snapshot bytes keyed by SnapshotId under the JJ store directory.

    If an object already exists for the ID, the bytes must match; otherwise an
    error is raised to avoid silent divergence.
    """

    root = store_root or DEFAULT_STORE_DIR
    path = _object_path(root, snapshot_id)
    path.parent.mkdir(parents=True, exist_ok=True)

    if path.exists():
        existing = path.read_bytes()
        if existing != data_bytes:
            raise SnapshotStorageError(f"Existing snapshot for {snapshot_id} differs from new content")
        return

    tmp_path = path.with_suffix(".tmp")
    tmp_path.write_bytes(data_bytes)
    tmp_path.replace(path)


def load_snapshot_bytes(snapshot_id: str, store_root: Optional[Path] = None) -> bytes:
    """Load snapshot bytes from the JJ store directory."""

    root = store_root or DEFAULT_STORE_DIR
    path = _object_path(root, snapshot_id)
    if not path.exists():
        raise SnapshotStorageError(f"Snapshot {snapshot_id} not found at {path}")
    return path.read_bytes()
