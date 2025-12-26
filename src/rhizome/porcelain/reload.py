"""Porcelain-facing helper to emit chunk events and trigger recompute."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

from rhizome.tools import recompute
from rhizome.workspace import WorkspaceRefusal, require_workspace_context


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
    try:
        require_workspace_context(log_path)
    except WorkspaceRefusal as exc:
        root_path = exc.context.root_path
        return {
            "status": "refused",
            "reason": exc.reason.value,
            "root_path": str(root_path) if root_path else None,
        }

    return recompute.apply_batch(
        log_path,
        events,
        preview=preview,
        quarantine=quarantine,
        allowed_actors=allowed_actors,
        allowed_tools=allowed_tools,
    )
