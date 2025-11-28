"""Helpers for projection hints on nodes/events."""

from __future__ import annotations

from typing import Dict, Optional


def anchor_uuid_hint(meta: Dict[str, object]) -> Optional[str]:
    """Extract the anchor UUID hint from a node meta.projection_hints."""

    projection_hints = meta.get("projection_hints")
    if not isinstance(projection_hints, dict):
        return None
    uuid_val = projection_hints.get("uuid")
    return str(uuid_val) if isinstance(uuid_val, str) else None
