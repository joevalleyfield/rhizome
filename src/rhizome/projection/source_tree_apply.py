"""Shared apply path for the source-tree projection."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, List, Optional

from rhizome.projection.frontier import (
    projection_base_snapshot_path,
    projection_frontier_matches,
    refresh_projection_frontier,
)
from rhizome.tools.recompute import apply_batch
from rhizome.workspace import (
    LEGACY_ROOT_MARKER,
    RHIZOME_ROOT_MARKER,
    WorkspaceRefusal,
    WorkspaceResolutionReason,
    require_complete_projection,
    require_projection_choice,
    require_projection_scope,
    require_workspace_context,
)


def apply_source_tree_events(
    log_path: Path,
    events: Iterable[dict],
    *,
    actor: Optional[str],
    default_actor: str,
    privileged_mode: Optional[str],
    tool: str,
    version: str,
    allowed_actors: Optional[List[str]] = None,
    allowed_tools: Optional[List[str]] = None,
) -> dict:
    try:
        context = require_workspace_context(log_path)
        projection = require_projection_choice(context, "source-tree", allow_default=True)
        require_complete_projection(context)
        require_projection_scope(context, projection)
    except WorkspaceRefusal as exc:
        if exc.reason == WorkspaceResolutionReason.NO_RHIZOME_ROOT:
            anchor = (log_path if log_path.is_dir() else log_path.parent).resolve()
            raise SystemExit(
                f"refused: missing {RHIZOME_ROOT_MARKER} (or {LEGACY_ROOT_MARKER}) under {anchor}"
            ) from exc
        raise SystemExit(f"refused: {exc.reason.value}") from exc

    if context.root_path and not privileged_mode:
        base_snapshot = projection_base_snapshot_path(context.root_path, projection)
        if not base_snapshot.exists():
            raise SystemExit("refused: projection_base_snapshot_missing")
        if not projection_frontier_matches(
            context.root_path,
            projection,
            log_path,
            base_snapshot_path=base_snapshot,
        ):
            raise SystemExit("refused: projection_frontier_mismatch")

    stamped: List[dict] = []
    for raw in events:
        event = dict(raw)
        event["actor"] = event.get("actor") or actor or default_actor
        metadata = event.get("metadata") or {}
        if metadata and not isinstance(metadata, dict):
            raise SystemExit("event metadata must be an object")
        if not isinstance(metadata, dict):
            metadata = {}
        if "privileged_mode" in metadata and not privileged_mode:
            raise SystemExit("refused: privileged_mode requires --repair or --import")
        if privileged_mode:
            existing = metadata.get("privileged_mode")
            if existing and existing != privileged_mode:
                raise SystemExit("refused: privileged_mode does not match flag")
            metadata.setdefault("privileged_mode", privileged_mode)
        metadata.setdefault("tool", tool)
        metadata.setdefault("version", version)
        event["metadata"] = metadata
        stamped.append(event)

    resolved_allowed_actors = allowed_actors
    if resolved_allowed_actors is None and actor:
        resolved_allowed_actors = [actor]
    resolved_allowed_tools = allowed_tools
    if resolved_allowed_tools is None:
        resolved_allowed_tools = [tool]

    result = apply_batch(
        log_path,
        stamped,
        preview=False,
        allowed_actors=resolved_allowed_actors,
        allowed_tools=resolved_allowed_tools,
    )
    if result.get("status") != "ok":  # pragma: no cover - guardrail
        raise SystemExit(f"failed to append event(s): {result}")
    if context.root_path:
        refresh_projection_frontier(context.root_path, projection, log_path)
    return result
