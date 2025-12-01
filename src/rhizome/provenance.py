"""Helpers for annotation-layer provenance edges."""

from __future__ import annotations

from typing import Iterable

from .graph import GraphEdge

PROVENANCE_EDGE_ROLES = frozenset({"annotates", "derived_from", "executed_from", "references"})


def is_provenance_edge(edge: GraphEdge) -> bool:
    """Return True if the edge encodes a provenance relation in the annotation layer."""

    if edge.type != "annotation":
        return False
    return edge.role in PROVENANCE_EDGE_ROLES if edge.role is not None else False


def validate_provenance_role(role: str | None) -> str:
    """Return the normalized role if it is a supported provenance verb."""

    if role is None:
        raise ValueError("provenance role must be provided")
    normalized = role.strip()
    if not normalized:
        raise ValueError("provenance role must be non-empty")
    if normalized not in PROVENANCE_EDGE_ROLES:
        raise ValueError(f"unsupported provenance role: {normalized}")
    return normalized


def provenance_roles() -> Iterable[str]:
    """Return the canonical provenance edge roles."""

    return tuple(PROVENANCE_EDGE_ROLES)
