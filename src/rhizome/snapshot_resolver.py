"""Snapshot rewrite manifest resolver.

Supports mapping old SnapshotIds to new ones via manifests, with multi-hop
resolution and missing-handling for provenance lookups.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, Optional


@dataclass(frozen=True)
class RewriteEntry:
    old_snapshot_id: str
    new_snapshot_id: str
    metadata: Optional[Dict[str, object]] = None


def resolve_snapshot_id(snapshot_id: str, manifests: Iterable[RewriteEntry]) -> str:
    """Resolve a snapshot id through rewrite manifests (multi-hop supported)."""

    mapping = {entry.old_snapshot_id: entry.new_snapshot_id for entry in manifests}
    visited: set[str] = set()
    current = snapshot_id
    while current in mapping:
        if current in visited:
            # Defensive guard against cycles; return current as-is.
            return current
        visited.add(current)
        current = mapping[current]
    return current


def apply_manifest(manifest: Dict[str, object]) -> Iterable[RewriteEntry]:
    """Convert a manifest mapping to RewriteEntry objects."""

    entries = manifest.get("entries") if isinstance(manifest, dict) else None
    if not isinstance(entries, list):
        return []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        old_id = entry.get("old_snapshot_id")
        new_id = entry.get("new_snapshot_id")
        if not old_id or not new_id:
            continue
        metadata = entry.get("metadata") if isinstance(entry.get("metadata"), dict) else None
        yield RewriteEntry(old_snapshot_id=old_id, new_snapshot_id=new_id, metadata=metadata)
