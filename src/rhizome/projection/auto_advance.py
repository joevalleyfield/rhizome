"""Automatic complete projection advancement."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from rhizome.projection.frontier import mark_projection_desynchronized, refresh_projection_frontier
from rhizome.workspace import WorkspaceResolutionReason, resolve_workspace_context
from rhizome.workspace.configuration import complete_projection_names


@dataclass(frozen=True)
class AutoAdvanceResult:
    projection: Optional[str]
    status: str
    error: Optional[str]


def _select_complete_projection(config) -> Optional[str]:
    names = complete_projection_names(config)
    if len(names) == 1:
        return names[0]
    return None


def auto_advance_complete_projection(log_path: Path) -> AutoAdvanceResult:
    context = resolve_workspace_context(log_path)
    if not context.in_jurisdiction:
        return AutoAdvanceResult(projection=None, status="skipped", error=context.reason.value)
    if context.configuration is None:
        return AutoAdvanceResult(
            projection=None,
            status="skipped",
            error=WorkspaceResolutionReason.NO_WORKSPACE_DECLARATION.value,
        )
    projection = _select_complete_projection(context.configuration)
    if projection is None:
        return AutoAdvanceResult(projection=None, status="skipped", error="no_single_complete_projection")
    try:
        refresh_projection_frontier(context.root_path, projection, log_path)
    except Exception as exc:  # pragma: no cover - safety net for filesystem errors
        if context.root_path:
            mark_projection_desynchronized(context.root_path, projection, log_path, reason=str(exc))
        return AutoAdvanceResult(projection=projection, status="unsynchronized", error=str(exc))
    return AutoAdvanceResult(projection=projection, status="ok", error=None)
