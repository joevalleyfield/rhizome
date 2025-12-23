"""Workspace jurisdiction resolution primitives.

Presence of a `.rhizome/` marker asserts Rhizome ownership over a directory
subtree (legacy `.rhizome-root` remains recognized during migration). All tools
that emit events or claim canonical meaning must resolve jurisdiction before
acting. Bypassing this gate is a bug.
"""

from .resolution import (
    LEGACY_ROOT_MARKER,
    RHIZOME_EVENT_LOG_NAME,
    RHIZOME_EVENTS_DIR,
    RHIZOME_ROOT_MARKER,
    WorkspaceContext,
    WorkspaceResolutionReason,
    default_event_log_path,
    resolve_workspace_context,
)

__all__ = [
    "RHIZOME_EVENT_LOG_NAME",
    "RHIZOME_EVENTS_DIR",
    "LEGACY_ROOT_MARKER",
    "RHIZOME_ROOT_MARKER",
    "WorkspaceContext",
    "WorkspaceResolutionReason",
    "default_event_log_path",
    "resolve_workspace_context",
]
