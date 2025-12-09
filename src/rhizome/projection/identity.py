"""Deterministic identity helpers for projections."""

from __future__ import annotations

from dataclasses import dataclass

from rhizome.identity import UUID, derive_namespace, namespace_from_url, stable_uuid

# Namespace derived from a fixed seed so all projections agree on anchor IDs.
_ORIGIN_NAMESPACE: UUID = namespace_from_url("rhizome:projection:origin")


@dataclass(frozen=True)
class ProjectionAnchor:
    """Anchor tuple used for ID derivation."""

    origin: str
    path: str
    anchor: str

    def as_tuple(self) -> tuple[str, str, str]:
        return (self.origin, self.path, self.anchor)


def projection_namespace(origin: str) -> UUID:
    """Namespace for a given projection origin."""

    return derive_namespace(_ORIGIN_NAMESPACE, origin)


def anchor_uuid(origin: str, path: str, anchor: str) -> str:
    """Stable UUID for an anchor tuple."""

    ns = projection_namespace(origin)
    return stable_uuid(ns, f"{path}#{anchor}")


def tag_for_origin(origin: str) -> str:
    """Canonical projection tag for nodes produced by an origin."""

    return f"projection:{origin}"
