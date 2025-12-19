"""Porcelain-facing helper to emit chunk events and trigger recompute."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

from rhizome.tools import recompute
from rhizome.workspace import resolve_workspace_context


def emit_and_recompute(
    log_path: Path,
    events: List[Dict[str, object]],
    *,
    preview: bool = False,
    quarantine: Optional[Path] = None,
    allowed_actors: Optional[List[str]] = None,
    allowed_tools: Optional[List[str]] = None,
) -> Dict[str, object]:
    """Emit a batch of events via recompute harness with provenance enforcement.

    Returns the recompute result (status, snapshot_id on success).
    """
    context = resolve_workspace_context(log_path)
    if not context.in_jurisdiction:
        return {
            "status": "refused",
            "reason": context.reason.value,
            "root_path": str(context.root_path) if context.root_path else None,
        }

    return recompute.apply_batch(
        log_path,
        events,
        preview=preview,
        quarantine=quarantine,
        allowed_actors=allowed_actors,
        allowed_tools=allowed_tools,
    )
