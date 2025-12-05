"""Shared helpers for identity projection diagnostics."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Set

from rhizome.graph import BackboneGraph, GraphEdge
from rhizome.nodes import Node


@dataclass(frozen=True)
class AnchorInfo:
    """Derived metadata for how a node participates in an identity projection."""

    origin: Optional[str]
    path: Optional[str]
    anchor: str


@dataclass(frozen=True)
class EventReference:
    """Track the source event and optional log context for a warning."""

    id: str
    source_path: Optional[str]
    line_number: Optional[int]
    source_line: Optional[str] = None

    def label(self) -> str:
        if self.source_path and self.line_number is not None:
            return f"{self.id} ({self.source_path}:{self.line_number})"
        if self.source_path:
            return f"{self.id} ({self.source_path})"
        return self.id

    def detail(self) -> Optional[str]:
        if self.source_line:
            return self.source_line.strip()
        return None


@dataclass(frozen=True)
class ProjectionWarning:
    """Guidance for projection anomalies tied to reducer/log invariants."""

    message: str
    reference: Optional[str] = None
    event_refs: Tuple[EventReference, ...] = field(default_factory=tuple)


def _safe_load_line(path: Optional[str], line_number: Optional[int]) -> Optional[str]:
    if not path or line_number is None:
        return None
    target = Path(path)
    if not target.exists():
        return None
    try:
        with target.open("r", encoding="utf-8") as f:
            for current, line in enumerate(f, start=1):
                if current == line_number:
                    return line.rstrip("\n")
    except OSError:
        return None
    return None


def build_identity_lookup(graph: BackboneGraph) -> Dict[str, Tuple[str, str, str]]:
    """Map stable UUIDs to their projection anchor tuples."""

    return {
        uuid_val: (origin, path, anchor)
        for (origin, path, anchor), uuid_val in graph.projection_identities.items()
    }


def derive_anchor_info(
    node: Node, identity_lookup: Dict[str, Tuple[str, str, str]]
) -> AnchorInfo:
    """Extract the anchor tuple for the given node."""

    hints = getattr(node.meta, "projection_hints", None) or {}
    anchor = hints.get("anchor")
    origin = hints.get("source")
    path = hints.get("path")

    uuid_candidate = hints.get("uuid") or node.id
    identity = identity_lookup.get(uuid_candidate) or identity_lookup.get(node.id)
    if identity:
        origin = origin or identity[0]
        path = path or identity[1]
        anchor = anchor or identity[2]

    anchor_value = anchor or node.id
    return AnchorInfo(origin=origin, path=path, anchor=anchor_value)


def collect_annotation_targets(
    graph: BackboneGraph, identity_lookup: Dict[str, Tuple[str, str, str]]
) -> Dict[str, List[Node]]:
    """Group annotation nodes by the id of the node they annotate."""

    targets: Dict[str, Dict[str, Node]] = defaultdict(dict)

    for edge in graph.edges.values():
        if edge.type != "annotation":
            continue
        from_node = graph.nodes.get(edge.from_id)
        to_node = graph.nodes.get(edge.to_id)
        if from_node is None or to_node is None:
            continue
        targets[edge.to_id][from_node.id] = from_node

    for node in graph.nodes.values():
        if node.type != "annotation":
            continue
        for embedded in node.semantic.edges:
            if embedded.kind != "annotation":
                continue
            if not embedded.to:
                continue
            if node.id in targets.get(embedded.to, {}):
                continue
            if embedded.to in graph.nodes:
                targets[embedded.to][node.id] = node

    return {target_id: list(nodes.values()) for target_id, nodes in targets.items()}


def identity_projection_warnings(graph: BackboneGraph) -> List[ProjectionWarning]:
    """Return lightweight diagnostics that highlight projection anomalies."""

    def _node_event_refs(nodes: List[Node]) -> Tuple[EventReference, ...]:
        seen: set[str] = set()
        refs: List[EventReference] = []
        for node in nodes:
            event_id = graph.node_event_ids.get(node.id)
            if event_id and event_id not in seen:
                seen.add(event_id)
                source_path, line_number = graph.event_locations.get(event_id, (None, None))
                refs.append(
                    EventReference(
                        id=event_id,
                        source_path=source_path,
                        line_number=line_number,
                        source_line=_safe_load_line(source_path, line_number),
                    )
                )
        return tuple(refs)

    def _edge_event_refs(edges: List[GraphEdge]) -> Tuple[EventReference, ...]:
        refs: List[EventReference] = []
        seen: set[str] = set()
        for edge in edges:
            event_id = graph.edge_event_ids.get(edge.id)
            if event_id and event_id not in seen:
                seen.add(event_id)
                source_path, line_number = graph.event_locations.get(event_id, (None, None))
                refs.append(
                    EventReference(
                        id=event_id,
                        source_path=source_path,
                        line_number=line_number,
                        source_line=_safe_load_line(source_path, line_number),
                    )
                )
        return tuple(refs)

    identity_lookup = build_identity_lookup(graph)

    warnings: List[ProjectionWarning] = []

    missing_anchor_nodes: List[Node] = []
    for node in graph.nodes.values():
        hints = getattr(node.meta, "projection_hints", None) or {}
        has_projection_origin = bool(hints.get("source")) or bool(hints.get("origin"))
        anchor_hint = hints.get("anchor")
        if has_projection_origin and not anchor_hint:
            missing_anchor_nodes.append(node)
    if missing_anchor_nodes:
        sample = ", ".join((node.name or node.id) for node in missing_anchor_nodes[:3])
        ellipsis = "…" if len(missing_anchor_nodes) > 3 else ""
        warnings.append(
            ProjectionWarning(
                message=(
                    f"{len(missing_anchor_nodes)} nodes declare projection hints without anchors "
                    f"({sample}{ellipsis})"
                ),
                reference="schema/projection.md#identity-rules",
                event_refs=_node_event_refs(missing_anchor_nodes[:3]),
            )
        )

    anchor_info_by_node = {
        node_id: derive_anchor_info(node, identity_lookup) for node_id, node in graph.nodes.items()
    }
    anchor_groups: Dict[Tuple[Optional[str], Optional[str], str], List[str]] = defaultdict(list)
    for node_id, info in anchor_info_by_node.items():
        key = (info.origin, info.path, info.anchor)
        anchor_groups[key].append(node_id)
    duplicate_groups = [
        (key, nodes)
        for key, nodes in anchor_groups.items()
        if len(nodes) > 1 and key[0] and key[1] and key[2]
    ]
    for (origin, path, anchor), nodes in duplicate_groups:
        node_refs = [graph.nodes[nid] for nid in nodes if nid in graph.nodes]
        warnings.append(
            ProjectionWarning(
                message=f"{len(nodes)} nodes share anchor {anchor} at {origin}/{path}",
                reference="schema/reducer.md (ID uniqueness)",
                event_refs=_node_event_refs(node_refs),
            )
        )

    annotation_targets = collect_annotation_targets(graph, identity_lookup)
    attached_annotation_ids: Set[str] = {
        annotation.id for annotations in annotation_targets.values() for annotation in annotations
    }
    orphan_annotations = [
        node
        for node in graph.nodes.values()
        if node.type == "annotation" and node.id not in attached_annotation_ids
    ]
    if orphan_annotations:
        warnings.append(
            ProjectionWarning(
                message=f"{len(orphan_annotations)} orphan annotations remain",
                reference="schema/projection.md#anchor-model",
                event_refs=_node_event_refs(orphan_annotations),
            )
        )

    dangling_edges = [
        edge
        for edge in graph.edges.values()
        if edge.from_id not in graph.nodes or edge.to_id not in graph.nodes
    ]
    if dangling_edges:
        warnings.append(
            ProjectionWarning(
                message=f"{len(dangling_edges)} edges reference missing nodes",
                reference="schema/reducer.md (Node existence invariant)",
                event_refs=_edge_event_refs(dangling_edges),
            )
        )

    return warnings
