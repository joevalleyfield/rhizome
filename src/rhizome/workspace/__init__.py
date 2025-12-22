"""Workspace jurisdiction resolution primitives.

Presence of a `.rhizome/` marker asserts Rhizome ownership over a directory
subtree (legacy `.rhizome-root` remains recognized during migration). All tools
that emit events or claim canonical meaning must resolve jurisdiction before
acting. Bypassing this gate is a bug.
"""

from .resolution import (
    LEGACY_ROOT_MARKER,
    RHIZOME_ROOT_MARKER,
    WorkspaceContext,
    WorkspaceResolutionReason,
    resolve_workspace_context,
)

__all__ = [
    "LEGACY_ROOT_MARKER",
    "RHIZOME_ROOT_MARKER",
    "WorkspaceContext",
    "WorkspaceResolutionReason",
    "resolve_workspace_context",
]
