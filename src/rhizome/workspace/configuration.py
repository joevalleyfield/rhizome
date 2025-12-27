"""Workspace configuration declaration primitives."""

from __future__ import annotations

import json
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Iterable, Optional

RHIZOME_ROOT_MARKER = ".rhizome"

WORKSPACE_CONFIGURATION_NAME = "workspace.json"
WORKSPACE_CONFIGURATION_FORMAT = "rhizome-workspace-configuration"
WORKSPACE_CONFIGURATION_VERSION = 1

DEFAULT_PROJECTION_NAME = "source-tree"
DEFAULT_PROJECTION_ROLE = "complete"
DEFAULT_PROJECTION_SCOPE = "."


class ProjectionRole(str, Enum):
    COMPLETE = "complete"
    INCOMPLETE = "incomplete"


@dataclass(frozen=True)
class ProjectionDeclaration:
    name: str
    role: ProjectionRole
    scope: Optional[str] = None


@dataclass(frozen=True)
class WorkspaceConfiguration:
    projections: tuple[ProjectionDeclaration, ...]


def projection_by_name(config: WorkspaceConfiguration, name: str) -> Optional[ProjectionDeclaration]:
    for projection in config.projections:
        if projection.name == name:
            return projection
    return None


def projection_names(config: WorkspaceConfiguration) -> tuple[str, ...]:
    return tuple(projection.name for projection in config.projections)


def complete_projection_names(config: WorkspaceConfiguration) -> tuple[str, ...]:
    return tuple(
        projection.name for projection in config.projections if projection.role == ProjectionRole.COMPLETE
    )


def has_complete_projection(config: WorkspaceConfiguration) -> bool:
    return any(projection.role == ProjectionRole.COMPLETE for projection in config.projections)


def workspace_configuration_path(root: Path) -> Path:
    return root / RHIZOME_ROOT_MARKER / WORKSPACE_CONFIGURATION_NAME


def default_workspace_configuration() -> WorkspaceConfiguration:
    return WorkspaceConfiguration(
        projections=(
            ProjectionDeclaration(
                name=DEFAULT_PROJECTION_NAME,
                role=ProjectionRole.COMPLETE,
                scope=DEFAULT_PROJECTION_SCOPE,
            ),
        )
    )


def workspace_configuration_dict(config: WorkspaceConfiguration) -> dict:
    return {
        "format": WORKSPACE_CONFIGURATION_FORMAT,
        "version": WORKSPACE_CONFIGURATION_VERSION,
        "projections": [
            {
                "name": projection.name,
                "role": projection.role.value,
                "scope": projection.scope,
            }
            for projection in config.projections
        ],
    }


def write_workspace_configuration(root: Path, config: WorkspaceConfiguration) -> Path:
    path = workspace_configuration_path(root)
    path.write_text(json.dumps(workspace_configuration_dict(config), indent=2) + "\n", encoding="utf-8")
    return path


def write_default_workspace_configuration(root: Path) -> Path:
    return write_workspace_configuration(root, default_workspace_configuration())


def _load_projection_declarations(entries: Iterable[object]) -> tuple[ProjectionDeclaration, ...]:
    declarations: list[ProjectionDeclaration] = []
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("projection declarations must be objects")
        name = entry.get("name")
        role = entry.get("role")
        scope = entry.get("scope")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("projection declaration requires a name")
        if not isinstance(role, str):
            raise ValueError("projection declaration requires a role")
        role_value = role.strip().lower()
        try:
            role_enum = ProjectionRole(role_value)
        except ValueError as exc:
            raise ValueError("projection declaration role must be complete or incomplete") from exc
        if scope is not None and not isinstance(scope, str):
            raise ValueError("projection declaration scope must be a string")
        declarations.append(ProjectionDeclaration(name=name.strip(), role=role_enum, scope=scope))
    if not declarations:
        raise ValueError("projection declarations cannot be empty")
    return tuple(declarations)


def load_workspace_configuration(root: Path) -> Optional[WorkspaceConfiguration]:
    path = workspace_configuration_path(root)
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("workspace configuration must be an object")
    fmt = data.get("format")
    if fmt is not None and fmt != WORKSPACE_CONFIGURATION_FORMAT:
        raise ValueError("workspace configuration format mismatch")
    version = data.get("version")
    if version is not None and version != WORKSPACE_CONFIGURATION_VERSION:
        raise ValueError("workspace configuration version mismatch")
    projections = data.get("projections")
    if not isinstance(projections, list):
        raise ValueError("workspace configuration requires projections list")
    return WorkspaceConfiguration(projections=_load_projection_declarations(projections))
