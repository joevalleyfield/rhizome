"""Workspace jurisdiction resolution primitives.

Presence of a `.rhizome-root` marker asserts Rhizome ownership over a directory
subtree. All tools that emit events or claim canonical meaning must resolve
jurisdiction before acting. Bypassing this gate is a bug.
"""

from .resolution import (
    RHIZOME_ROOT_MARKER,
    WorkspaceContext,
    WorkspaceResolutionReason,
    resolve_workspace_context,
)

__all__ = [
    "RHIZOME_ROOT_MARKER",
    "WorkspaceContext",
    "WorkspaceResolutionReason",
    "resolve_workspace_context",
]
