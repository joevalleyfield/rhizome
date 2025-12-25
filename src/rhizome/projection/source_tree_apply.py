"""Shared apply path for the source-tree projection."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, List, Optional

from rhizome.tools.recompute import apply_batch
from rhizome.workspace import LEGACY_ROOT_MARKER, RHIZOME_ROOT_MARKER, resolve_workspace_context


def apply_source_tree_events(
    log_path: Path,
    events: Iterable[dict],
    *,
    actor: Optional[str],
    default_actor: str,
    tool: str,
    version: str,
    allowed_actors: Optional[List[str]] = None,
    allowed_tools: Optional[List[str]] = None,
) -> dict:
    context = resolve_workspace_context(log_path)
    if not context.in_jurisdiction:
        anchor = (log_path if log_path.is_dir() else log_path.parent).resolve()
        raise SystemExit(
            f"refused: missing {RHIZOME_ROOT_MARKER} (or {LEGACY_ROOT_MARKER}) under {anchor}"
        )

    stamped: List[dict] = []
    for raw in events:
        event = dict(raw)
        event["actor"] = event.get("actor") or actor or default_actor
        metadata = event.get("metadata") or {}
        if metadata and not isinstance(metadata, dict):
            raise SystemExit("event metadata must be an object")
        if not isinstance(metadata, dict):
            metadata = {}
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
    return result
