"""Resolve Rhizome jurisdiction for filesystem paths.

Presence of a `.rhizome/` marker asserts Rhizome ownership over a directory
subtree (legacy `.rhizome-root` remains recognized during migration). Workspace
existence additionally requires a declared configuration.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Optional, Union

from .configuration import (
    WorkspaceConfiguration,
    has_complete_projection,
    load_workspace_configuration,
    projection_by_name,
    projection_names,
)

RHIZOME_ROOT_MARKER = ".rhizome"
LEGACY_ROOT_MARKER = ".rhizome-root"
RHIZOME_EVENTS_DIR = "events"
RHIZOME_EVENT_LOG_NAME = "events.jsonl"


class WorkspaceResolutionReason(str, Enum):
    RHIZOME_OWNED = "rhizome_owned"
    NO_RHIZOME_ROOT = "no_rhizome_root"
    NO_WORKSPACE_DECLARATION = "no_workspace_declaration"
    INVALID_WORKSPACE_DECLARATION = "invalid_workspace_declaration"
    NO_COMPLETE_PROJECTION = "no_complete_projection"
    PROJECTION_UNDECLARED = "projection_undeclared"
    PROJECTION_SCOPE_MISSING = "projection_scope_missing"
    PROJECTION_SCOPE_MISMATCH = "projection_scope_mismatch"
    PROJECTION_AMBIGUOUS = "projection_ambiguous"


class WorkspaceRefusal(RuntimeError):
    def __init__(self, context: "WorkspaceContext") -> None:
        super().__init__(context.reason.value)
        self.context = context
        self.reason = context.reason


@dataclass(frozen=True)
class WorkspaceContext:
    root_path: Optional[Path]
    in_jurisdiction: bool
    reason: WorkspaceResolutionReason
    configuration: Optional[WorkspaceConfiguration] = None


def default_event_log_path(root: Path) -> Path:
    return root / RHIZOME_ROOT_MARKER / RHIZOME_EVENTS_DIR / RHIZOME_EVENT_LOG_NAME


def resolve_workspace_context(path: Union[str, Path]) -> WorkspaceContext:
    """Return the nearest Rhizome root and jurisdiction status for a path."""
    target = Path(path).expanduser()
    anchor = target if target.is_dir() else target.parent
    root = _find_workspace_root(anchor)
    if root is None:
        return WorkspaceContext(
            root_path=None,
            in_jurisdiction=False,
            reason=WorkspaceResolutionReason.NO_RHIZOME_ROOT,
            configuration=None,
        )
    try:
        configuration = load_workspace_configuration(root)
    except ValueError:
        return WorkspaceContext(
            root_path=root,
            in_jurisdiction=False,
            reason=WorkspaceResolutionReason.INVALID_WORKSPACE_DECLARATION,
            configuration=None,
        )
    if configuration is None:
        return WorkspaceContext(
            root_path=root,
            in_jurisdiction=False,
            reason=WorkspaceResolutionReason.NO_WORKSPACE_DECLARATION,
            configuration=None,
        )
    return WorkspaceContext(
        root_path=root,
        in_jurisdiction=True,
        reason=WorkspaceResolutionReason.RHIZOME_OWNED,
        configuration=configuration,
    )


def require_workspace_context(path: Union[str, Path]) -> WorkspaceContext:
    context = resolve_workspace_context(path)
    if not context.in_jurisdiction:
        raise WorkspaceRefusal(context)
    return context


def require_complete_projection(context: WorkspaceContext) -> WorkspaceContext:
    if context.configuration is None:
        raise WorkspaceRefusal(
            WorkspaceContext(
                root_path=context.root_path,
                in_jurisdiction=False,
                reason=WorkspaceResolutionReason.NO_WORKSPACE_DECLARATION,
                configuration=None,
            )
        )
    if not has_complete_projection(context.configuration):
        raise WorkspaceRefusal(
            WorkspaceContext(
                root_path=context.root_path,
                in_jurisdiction=False,
                reason=WorkspaceResolutionReason.NO_COMPLETE_PROJECTION,
                configuration=context.configuration,
            )
        )
    return context


def require_projection_scope(context: WorkspaceContext, projection_name: str) -> WorkspaceContext:
    if context.configuration is None:
        raise WorkspaceRefusal(
            WorkspaceContext(
                root_path=context.root_path,
                in_jurisdiction=False,
                reason=WorkspaceResolutionReason.NO_WORKSPACE_DECLARATION,
                configuration=None,
            )
        )
    projection = projection_by_name(context.configuration, projection_name)
    if projection is None:
        raise WorkspaceRefusal(
            WorkspaceContext(
                root_path=context.root_path,
                in_jurisdiction=False,
                reason=WorkspaceResolutionReason.PROJECTION_UNDECLARED,
                configuration=context.configuration,
            )
        )
    scope = projection.scope
    if scope is None or not scope.strip():
        raise WorkspaceRefusal(
            WorkspaceContext(
                root_path=context.root_path,
                in_jurisdiction=False,
                reason=WorkspaceResolutionReason.PROJECTION_SCOPE_MISSING,
                configuration=context.configuration,
            )
        )
    normalized = scope.strip()
    if normalized not in {".", "./"}:
        raise WorkspaceRefusal(
            WorkspaceContext(
                root_path=context.root_path,
                in_jurisdiction=False,
                reason=WorkspaceResolutionReason.PROJECTION_SCOPE_MISMATCH,
                configuration=context.configuration,
            )
        )
    return context


def require_projection_choice(
    context: WorkspaceContext, requested: Optional[str], *, allow_default: bool = True
) -> str:
    if context.configuration is None:
        raise WorkspaceRefusal(
            WorkspaceContext(
                root_path=context.root_path,
                in_jurisdiction=False,
                reason=WorkspaceResolutionReason.NO_WORKSPACE_DECLARATION,
                configuration=None,
            )
        )
    names = projection_names(context.configuration)
    if requested:
        if requested not in names:
            raise WorkspaceRefusal(
                WorkspaceContext(
                    root_path=context.root_path,
                    in_jurisdiction=False,
                    reason=WorkspaceResolutionReason.PROJECTION_UNDECLARED,
                    configuration=context.configuration,
                )
            )
        return requested
    if len(names) == 1 and allow_default:
        return names[0]
    raise WorkspaceRefusal(
        WorkspaceContext(
            root_path=context.root_path,
            in_jurisdiction=False,
            reason=WorkspaceResolutionReason.PROJECTION_AMBIGUOUS,
            configuration=context.configuration,
        )
    )


def _find_workspace_root(start: Path) -> Optional[Path]:
    current = start
    while True:
        marker = current / RHIZOME_ROOT_MARKER
        legacy_marker = current / LEGACY_ROOT_MARKER
        if legacy_marker.exists():
            return current
        if marker.exists():
            manifest = marker / "manifest.json"
            if manifest.exists():
                return current
        if current.parent == current:
            return None
        current = current.parent
