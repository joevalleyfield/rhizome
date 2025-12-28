"""Projection synchrony frontier helpers."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple

from rhizome.event_log import replay_events
from rhizome.snapshot import load_snapshot, snapshot_dict
from rhizome.canonical_snapshot import snapshot_identity

FRONTIER_FORMAT = "rhizome-projection-frontier"
FRONTIER_VERSION = 1


@dataclass(frozen=True)
class ProjectionFrontier:
    projection: str
    log_hash: Optional[str]
    log_length: int
    synced: bool = True
    error: Optional[str] = None
    carrier_kind: Optional[str] = None
    carrier_revision: Optional[str] = None
    base_snapshot_id: Optional[str] = None


def projection_frontier_path(root: Path, projection: str) -> Path:
    return root / ".rhizome" / "projections" / projection / "frontier.json"


def projection_base_snapshot_path(root: Path, projection: str) -> Path:
    return root / ".rhizome" / "projections" / projection / "base_snapshot.json"


def _log_head(log_path: Path) -> Tuple[Optional[str], int]:
    last_hash: Optional[str] = None
    count = 0
    for entry in replay_events(log_path):
        last_hash = entry.hash
        count += 1
    return last_hash, count


def load_projection_frontier(root: Path, projection: str) -> Optional[ProjectionFrontier]:
    path = projection_frontier_path(root, projection)
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("projection frontier must be an object")
    fmt = data.get("format")
    if fmt is not None and fmt != FRONTIER_FORMAT:
        raise ValueError("projection frontier format mismatch")
    version = data.get("version")
    if version is not None and version != FRONTIER_VERSION:
        raise ValueError("projection frontier version mismatch")
    log_hash = data.get("log_hash")
    if log_hash is not None and not isinstance(log_hash, str):
        raise ValueError("projection frontier log_hash must be a string")
    log_length = data.get("log_length")
    if not isinstance(log_length, int):
        raise ValueError("projection frontier log_length must be an integer")
    synced = data.get("synced", True)
    if not isinstance(synced, bool):
        raise ValueError("projection frontier synced must be a boolean")
    error = data.get("error")
    if error is not None and not isinstance(error, str):
        raise ValueError("projection frontier error must be a string")
    carrier_kind = data.get("carrier_kind")
    if carrier_kind is not None and not isinstance(carrier_kind, str):
        raise ValueError("projection frontier carrier_kind must be a string")
    carrier_revision = data.get("carrier_revision")
    if carrier_revision is not None and not isinstance(carrier_revision, str):
        raise ValueError("projection frontier carrier_revision must be a string")
    base_snapshot_id = data.get("base_snapshot_id")
    if base_snapshot_id is not None and not isinstance(base_snapshot_id, str):
        raise ValueError("projection frontier base_snapshot_id must be a string")
    name = data.get("projection") or projection
    if not isinstance(name, str):
        raise ValueError("projection frontier projection must be a string")
    return ProjectionFrontier(
        projection=name,
        log_hash=log_hash,
        log_length=log_length,
        synced=synced,
        error=error,
        carrier_kind=carrier_kind,
        carrier_revision=carrier_revision,
        base_snapshot_id=base_snapshot_id,
    )


def write_projection_frontier(root: Path, frontier: ProjectionFrontier) -> Path:
    path = projection_frontier_path(root, frontier.projection)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "format": FRONTIER_FORMAT,
        "version": FRONTIER_VERSION,
        "projection": frontier.projection,
        "log_hash": frontier.log_hash,
        "log_length": frontier.log_length,
        "synced": frontier.synced,
        "error": frontier.error,
        "carrier_kind": frontier.carrier_kind,
        "carrier_revision": frontier.carrier_revision,
        "base_snapshot_id": frontier.base_snapshot_id,
    }
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return path


def refresh_projection_frontier(
    root: Path,
    projection: str,
    log_path: Path,
    *,
    carrier_kind: Optional[str] = None,
    carrier_revision: Optional[str] = None,
    base_snapshot_id: Optional[str] = None,
) -> ProjectionFrontier:
    log_hash, log_length = _log_head(log_path)
    frontier = ProjectionFrontier(
        projection=projection,
        log_hash=log_hash,
        log_length=log_length,
        synced=True,
        carrier_kind=carrier_kind,
        carrier_revision=carrier_revision,
        base_snapshot_id=base_snapshot_id,
    )
    write_projection_frontier(root, frontier)
    return frontier


def projection_frontier_matches(
    root: Path,
    projection: str,
    log_path: Path,
    *,
    base_snapshot_path: Optional[Path] = None,
) -> bool:
    frontier = load_projection_frontier(root, projection)
    if frontier is None:
        return True
    if not frontier.synced:
        return False
    log_hash, _ = _log_head(log_path)
    if frontier.log_hash != log_hash:
        return False
    if frontier.base_snapshot_id and base_snapshot_path:
        if not base_snapshot_path.exists():
            return False
        graph = load_snapshot(base_snapshot_path)
        ident = snapshot_identity(snapshot_dict(graph))
        return ident.get("snapshot_id") == frontier.base_snapshot_id
    return True


def mark_projection_desynchronized(
    root: Path,
    projection: str,
    log_path: Path,
    *,
    reason: str,
    carrier_kind: Optional[str] = None,
    carrier_revision: Optional[str] = None,
    base_snapshot_id: Optional[str] = None,
) -> ProjectionFrontier:
    log_hash, log_length = _log_head(log_path)
    frontier = ProjectionFrontier(
        projection=projection,
        log_hash=log_hash,
        log_length=log_length,
        synced=False,
        error=reason,
        carrier_kind=carrier_kind,
        carrier_revision=carrier_revision,
        base_snapshot_id=base_snapshot_id,
    )
    write_projection_frontier(root, frontier)
    return frontier
