"""Projection-aware node resolution helpers."""

from __future__ import annotations

from typing import Dict, Iterable, Optional

from rhizome.nodes import Node


def index_by_projection_uuid(nodes: Iterable[Node]) -> Dict[str, Node]:
    """Build a mapping from projection_hints.uuid to node."""

    out: Dict[str, Node] = {}
    for node in nodes:
        hints = getattr(node.meta, "projection_hints", None)
        if isinstance(hints, dict):
            uuid_val = hints.get("uuid")
            if isinstance(uuid_val, str):
                out[uuid_val] = node
    return out


def resolve_node_any(
    identifier: str,
    *,
    by_id: Dict[str, Node],
    by_name: Dict[str, Node],
    by_name_lower: Dict[str, Node],
    by_uuid: Dict[str, Node],
    allow_prefix: bool = True,
) -> Optional[Node]:
    """Resolve a node by projection uuid first, then id, name, lower(name).

    Supports partial UUID matches when allow_prefix is True.
    """

    ident_lower = identifier.lower()
    if identifier in by_uuid:
        return by_uuid[identifier]
    if allow_prefix:
        partial_matches = [node for uuid_val, node in by_uuid.items() if uuid_val.lower().startswith(ident_lower)]
        if len(partial_matches) == 1:
            return partial_matches[0]
    if identifier in by_id:
        return by_id[identifier]
    if identifier in by_name:
        return by_name[identifier]
    if ident_lower in by_name_lower:
        return by_name_lower[ident_lower]
    return None
