"""Automatic complete projection advancement."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from rhizome.event_log import EventLogEntry, replay_events
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.projection.frontier import (
    mark_projection_desynchronized,
    projection_base_snapshot_path,
    refresh_projection_frontier,
)
from rhizome.projection.source_tree_carrier import CARRIER_KIND, carrier_root, materialize_source_tree_carrier
from rhizome.snapshot import save_snapshot, snapshot_dict
from rhizome.canonical_snapshot import snapshot_identity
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
    if context.root_path is None:
        return AutoAdvanceResult(projection=projection, status="skipped", error="missing_workspace_root")
    try:
        graph = reduce_events(BackboneGraph(), replay_events(log_path))
        carrier_revision = None
        carrier_kind = None
        base_snapshot_id = None
        if projection == "source-tree":
            carrier_kind = CARRIER_KIND
            carrier_revision = materialize_source_tree_carrier(graph, context.root_path)
            nodes_dir = carrier_root(context.root_path) / "nodes"
            from rhizome.projection.source_tree import plan_source_tree_changes
            surface_events = plan_source_tree_changes(nodes_dir, BackboneGraph())
            surface_graph = BackboneGraph()
            reduce_events(surface_graph, [EventLogEntry.from_dict(evt) for evt in surface_events])
            base_snapshot = projection_base_snapshot_path(context.root_path, projection)
            base_snapshot.parent.mkdir(parents=True, exist_ok=True)
            save_snapshot(surface_graph, base_snapshot)
            base_ident = snapshot_identity(snapshot_dict(surface_graph))
            base_snapshot_id = base_ident["snapshot_id"]
        refresh_projection_frontier(
            context.root_path,
            projection,
            log_path,
            carrier_kind=carrier_kind,
            carrier_revision=carrier_revision,
            base_snapshot_id=base_snapshot_id,
        )
    except Exception as exc:  # pragma: no cover - safety net for filesystem errors
        if context.root_path:
            mark_projection_desynchronized(
                context.root_path,
                projection,
                log_path,
                reason=str(exc),
                carrier_kind=CARRIER_KIND if projection == "source-tree" else None,
            )
        return AutoAdvanceResult(projection=projection, status="unsynchronized", error=str(exc))
    return AutoAdvanceResult(projection=projection, status="ok", error=None)
