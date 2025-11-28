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


def resolve_node_any(identifier: str, *, by_id: Dict[str, Node], by_name: Dict[str, Node], by_uuid: Dict[str, Node]) -> Optional[Node]:
    """Resolve a node by id, name, or projection uuid."""

    if identifier in by_id:
        return by_id[identifier]
    if identifier in by_name:
        return by_name[identifier]
    if identifier in by_uuid:
        return by_uuid[identifier]
    return None
