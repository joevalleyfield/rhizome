"""Workspace jurisdiction resolution primitives.

Presence of a `.rhizome/` marker asserts Rhizome ownership over a directory
subtree (legacy `.rhizome-root` remains recognized during migration). All tools
that emit events or claim canonical meaning must resolve jurisdiction before
acting. Bypassing this gate is a bug.
"""

from .configuration import (
    ProjectionDeclaration,
    ProjectionRole,
    WorkspaceConfiguration,
    has_complete_projection,
    projection_by_name,
    projection_names,
    complete_projection_names,
    default_workspace_configuration,
    load_workspace_configuration,
    write_default_workspace_configuration,
    write_workspace_configuration,
    workspace_configuration_path,
)
from .resolution import (
    LEGACY_ROOT_MARKER,
    RHIZOME_EVENT_LOG_NAME,
    RHIZOME_EVENTS_DIR,
    RHIZOME_ROOT_MARKER,
    WorkspaceContext,
    WorkspaceRefusal,
    WorkspaceResolutionReason,
    default_event_log_path,
    require_complete_projection,
    require_projection_choice,
    require_projection_scope,
    require_workspace_context,
    resolve_workspace_context,
)

__all__ = [
    "RHIZOME_EVENT_LOG_NAME",
    "RHIZOME_EVENTS_DIR",
    "LEGACY_ROOT_MARKER",
    "RHIZOME_ROOT_MARKER",
    "ProjectionDeclaration",
    "ProjectionRole",
    "WorkspaceConfiguration",
    "has_complete_projection",
    "projection_by_name",
    "projection_names",
    "complete_projection_names",
    "WorkspaceContext",
    "WorkspaceRefusal",
    "WorkspaceResolutionReason",
    "default_event_log_path",
    "default_workspace_configuration",
    "load_workspace_configuration",
    "require_complete_projection",
    "require_projection_choice",
    "require_projection_scope",
    "require_workspace_context",
    "resolve_workspace_context",
    "write_default_workspace_configuration",
    "write_workspace_configuration",
    "workspace_configuration_path",
]
