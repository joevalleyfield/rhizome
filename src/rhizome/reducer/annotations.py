"""Reducer helpers for annotation/meta events."""

from __future__ import annotations

from typing import Dict

from rhizome.graph import BackboneGraph, apply_event
from rhizome.nodes import Node


def apply_meta_event(graph: BackboneGraph, event) -> None:
    """Handle meta_attached/meta_detached by updating node meta in place.

    For now this preserves projection hints/tags/order when meta is attached with
    known keys; detaches are ignored to avoid breaking projection identity.
    """

    etype = event.type
    payload: Dict[str, object] = event.payload  # type: ignore[assignment]

    if etype not in {"meta_attached", "meta_detached"}:
        raise ValueError("apply_meta_event only handles meta events")

    target_type = payload.get("target_type")
    target_id = payload.get("target_id")
    meta_obj = payload.get("meta")

    if target_type != "node" or not isinstance(target_id, str):
        # Current reducer only supports node meta; ignore edge meta for now.
        return

    node = graph.nodes.get(target_id)
    if node is None:
        # Ignore dangling meta events; higher layers may surface warnings.
        return

    # Only support attachments for now; detachments are no-ops to avoid erasing projection hints.
    if etype == "meta_attached" and isinstance(meta_obj, dict):
        projection_hints = getattr(node.meta, "projection_hints", None) or {}
        hints = meta_obj.get("projection_hints")
        if isinstance(hints, dict):
            projection_hints = {**projection_hints, **{k: v for k, v in hints.items() if isinstance(v, str)}}

        updated_meta = node.meta
        updated_meta.projection_hints = projection_hints or None
        graph.update_node(
            Node(
                type=node.type,
                id=node.id,
                name=node.name,
                semantic=node.semantic,
                body=node.body,
                meta=updated_meta,
            )
        )
