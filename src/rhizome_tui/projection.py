"""Minimal TUI projection helpers and registry."""

from __future__ import annotations

from collections import defaultdict
import json
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Protocol, Tuple, Type, Set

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

    def label(self) -> str:
        if self.source_path and self.line_number is not None:
            return f"{self.id} ({self.source_path}:{self.line_number})"
        if self.source_path:
            return f"{self.id} ({self.source_path})"
        return self.id


@dataclass(frozen=True)
class ProjectionWarning:
    """Guidance for projection anomalies tied to reducer/log invariants."""

    message: str
    reference: Optional[str] = None
    event_refs: Tuple[EventReference, ...] = field(default_factory=tuple)


@dataclass
class TreeEntry:
    """Single entry inside the projection tree view."""

    entry_id: str
    label: str
    node_id: Optional[str]
    children: List["TreeEntry"] = field(default_factory=list)
    expanded: bool = True


@dataclass
class TreeModel:
    """Tree composed of entries for the current projection."""

    roots: List[TreeEntry]


def _build_identity_lookup(graph: BackboneGraph) -> Dict[str, Tuple[str, str, str]]:
    """Map stable UUIDs to their projection anchor tuples."""

    return {
        uuid_val: (origin, path, anchor)
        for (origin, path, anchor), uuid_val in graph.projection_identities.items()
    }


def _group_semantic_edges(
    graph: BackboneGraph,
) -> Tuple[Dict[str, List[GraphEdge]], Dict[str, List[GraphEdge]]]:
    """Group semantic edges by their source and target nodes."""

    outgoing: Dict[str, List[GraphEdge]] = defaultdict(list)
    incoming: Dict[str, List[GraphEdge]] = defaultdict(list)
    for edge in graph.edges.values():
        if edge.type != "semantic":
            continue
        outgoing[edge.from_id].append(edge)
        incoming[edge.to_id].append(edge)
    return outgoing, incoming


def _node_display_name(node: Optional[Node]) -> str:
    """Return the most helpful name available for a node."""

    if node is None:
        return "<missing node>"
    return node.name or node.id


NODE_TYPE_LABELS: Dict[str, str] = {
    "definition": "Definition",
    "instance": "Instance",
    "annotation": "Annotation",
}


class Projection(Protocol):
    """Public projection interface for the TUI."""

    name: str
    label: str

    def render_tree(self, graph: BackboneGraph) -> TreeModel:
        ...

    def render_detail(self, node_id: str, graph: BackboneGraph) -> str:
        ...


class ProjectionRegistry:
    """Maintain an ordered registry of projection providers."""

    def __init__(self, projections: List[Type[Projection]]) -> None:
        if not projections:
            raise ValueError("projection registry requires at least one projection")
        self._constructors = projections
        self._by_name: Dict[str, Type[Projection]] = {proj.name: proj for proj in projections}

    def names(self) -> List[str]:
        return [proj.name for proj in self._constructors]

    def default_name(self) -> str:
        return self._constructors[0].name

    def get(self, name: Optional[str]) -> Projection:
        if name is None:
            name = self.default_name()
        constructor = self._by_name.get(name)
        if constructor is None:
            raise KeyError(f"unknown projection {name}")
        return constructor()

    def next_projection(self, current: Optional[str]) -> str:
        names = self.names()
        if not names:
            raise RuntimeError("no projections registered")
        if current not in names:
            return names[0]
        idx = names.index(current)
        return names[(idx + 1) % len(names)]


def _identity_render_tree(graph: BackboneGraph) -> TreeModel:
    """Build a deterministic tree of anchor nodes + attachments."""

    identity_lookup = _build_identity_lookup(graph)
    semantic_outgoing, semantic_incoming = _group_semantic_edges(graph)

    anchor_info_by_node: Dict[str, AnchorInfo] = {
        node_id: _derive_anchor_info(node, identity_lookup)
        for node_id, node in graph.nodes.items()
    }

    annotation_targets = _collect_annotation_targets(graph, identity_lookup)

    base_nodes = sorted(
        (node for node in graph.nodes.values() if node.type != "annotation"),
        key=lambda n: _node_sort_key(n, anchor_info_by_node.get(n.id)),
    )

    roots: List[TreeEntry] = []
    displayed_nodes: set[str] = set()

    for node in base_nodes:
        info = anchor_info_by_node.get(node.id)
        entry = _build_anchor_entry(
            node,
            info,
            annotation_targets.get(node.id, []),
            identity_lookup,
            semantic_outgoing.get(node.id, []),
            semantic_incoming.get(node.id, []),
        )
        roots.append(entry)
        displayed_nodes.add(node.id)
        for child in entry.children:
            if child.node_id:
                displayed_nodes.add(child.node_id)

    orphans = [
        node
        for node in graph.nodes.values()
        if node.type == "annotation" and node.id not in displayed_nodes
    ]

    if orphans:
        orphan_root = TreeEntry(entry_id="group:orphans", label="Orphan annotations", node_id=None)
        for node in sorted(
            orphans, key=lambda n: _node_sort_key(n, anchor_info_by_node.get(n.id))
        ):
            orphan_root.children.append(_node_entry(node))
            displayed_nodes.add(node.id)
        roots.append(orphan_root)

    return TreeModel(roots=roots)


def _identity_render_detail(node_id: str, graph: BackboneGraph) -> str:
    """Render a plain-text detail view for a single node."""

    node = graph.nodes.get(node_id)
    if node is None:
        return f"node {node_id} not found"

    outgoing_edges_map, incoming_edges_map = _group_semantic_edges(graph)
    identity_lookup = _build_identity_lookup(graph)
    annotation_targets = _collect_annotation_targets(graph, identity_lookup)
    attached_annotations = annotation_targets.get(node.id, [])
    incoming_list = incoming_edges_map.get(node.id, [])
    outgoing_list = outgoing_edges_map.get(node.id, [])
    anchor_info = _derive_anchor_info(node, identity_lookup)

    lines: List[str] = []
    name_or_id = node.name or node.id
    lines.append(f"{name_or_id} [{node.type}]")
    lines.append(f"id: {node.id}")

    if node.meta.tags:
        lines.append(f"tags: {', '.join(node.meta.tags)}")

    if node.meta.role:
        lines.append(f"role: {node.meta.role}")
    if node.meta.state:
        lines.append(f"state: {node.meta.state}")
    if node.meta.thread:
        lines.append(f"thread: {node.meta.thread}")

    if node.meta.projection_hints:
        lines.append("projection hints:")
        for key, value in sorted(node.meta.projection_hints.items()):
            lines.append(f"  {key}: {value}")

    lines.append("")
    lines.append("anchor context:")
    lines.append(f"  anchor: {anchor_info.anchor}")
    lines.append(f"  origin: {anchor_info.origin or '(missing)'}")
    lines.append(f"  path: {anchor_info.path or '(missing)'}")
    lines.append(f"  semantic children: {len(outgoing_list)}")
    lines.append(f"  semantic parents: {len(incoming_list)}")
    lines.append(f"  annotations: {len(attached_annotations)}")

    warnings = identity_projection_warnings(graph)
    lines.append("")
    lines.append("warnings:")
    if warnings:
        for warning in warnings:
            lines.append(f"- {warning.message}")
            if warning.event_refs:
                events_line = ", ".join(ref.label() for ref in warning.event_refs)
                lines.append(f"    events: {events_line}")
            if warning.reference:
                lines.append(f"    -> see {warning.reference}")
    else:
        lines.append("  (none)")

    lines.append(f"body format: {node.body.format}")
    preview_label = "definition text" if node.type == "definition" else "body preview"
    preview_lines = _body_preview(
        node.body.content, max_lines=10 if node.type == "definition" else 5
    )
    lines.append(f"{preview_label}:")
    lines.extend(preview_lines)

    lines.append("")
    lines.append("incoming semantic edges:")
    # incoming_list already computed above
    if incoming_list:
        lines.extend(_format_semantic_edge_lines(incoming_list, graph, incoming=True))
    else:
        lines.append("  (none)")

    lines.append("")
    lines.append("outgoing semantic edges:")
    if outgoing_list:
        lines.extend(_format_semantic_edge_lines(outgoing_list, graph, incoming=False))
    else:
        lines.append("  (none)")

    lines.append("")
    lines.append("annotations:")
    if attached_annotations:
        for annotation in sorted(
            attached_annotations, key=lambda n: (n.name or n.id)
        ):
            lines.append(f"- {_format_node_label(annotation)}")
    else:
        lines.append("  (none)")

    return "\n".join(lines)


def _collect_annotation_targets(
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

    return {
        target_id: sorted(
            nodes.values(),
            key=lambda n: _node_sort_key(n, _derive_anchor_info(n, identity_lookup)),
        )
        for target_id, nodes in targets.items()
    }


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
                refs.append(EventReference(id=event_id, source_path=source_path, line_number=line_number))
        return tuple(refs)

    def _edge_event_refs(edges: List[GraphEdge]) -> Tuple[EventReference, ...]:
        refs: List[EventReference] = []
        seen: set[str] = set()
        for edge in edges:
            event_id = graph.edge_event_ids.get(edge.id)
            if event_id and event_id not in seen:
                seen.add(event_id)
                source_path, line_number = graph.event_locations.get(event_id, (None, None))
                refs.append(EventReference(id=event_id, source_path=source_path, line_number=line_number))
        return tuple(refs)

    identity_lookup = _build_identity_lookup(graph)
    anchor_info_by_node = {
        node_id: _derive_anchor_info(node, identity_lookup) for node_id, node in graph.nodes.items()
    }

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

    annotation_targets = _collect_annotation_targets(graph, identity_lookup)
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


def _derive_anchor_info(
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


def _build_anchor_entry(
    node: Node,
    info: Optional[AnchorInfo],
    attachments: List[Node],
    identity_lookup: Dict[str, Tuple[str, str, str]],
    outgoing_edges: List[GraphEdge],
    incoming_edges: List[GraphEdge],
) -> TreeEntry:
    """Create a tree entry for an anchor node plus attachments."""

    anchor_label = _format_anchor_label(info)
    node_label = _format_node_label(node)
    children_count = len(outgoing_edges)
    annotation_count = len(attachments)
    stats = _format_anchor_stats(children_count, annotation_count, len(incoming_edges))
    label = f"{anchor_label} — {node_label}"
    if stats:
        label = f"{label} | {stats}"
    entry = TreeEntry(entry_id=f"node-root:{node.id}", label=label, node_id=node.id)
    for target in sorted(
        attachments, key=lambda n: _node_sort_key(n, _derive_anchor_info(n, identity_lookup))
    ):
        entry.children.append(_node_entry(target))
    return entry


def _node_entry(node: Node) -> TreeEntry:
    label = _format_node_label(node)
    if node.meta.role:
        label = f"{label} ({node.meta.role})"
    return TreeEntry(entry_id=f"node:{node.id}", label=label, node_id=node.id)


def _format_anchor_label(info: Optional[AnchorInfo]) -> str:
    if info is None:
        return "⭘ orphan"

    anchor_text = info.anchor or "unknown"
    context = ":".join(filter(None, (info.origin, info.path)))
    icon = "📌" if context else "🔸"
    label = f"{icon} {anchor_text}"
    if context:
        label = f"{label} ({context})"
    return label


def _format_anchor_stats(child_artifacts: int, annotation_count: int, incoming_edges: int) -> str:
    """Create a compact summary of anchor diagnostics."""

    if child_artifacts == 0 and annotation_count == 0 and incoming_edges == 0:
        return ""
    parts = [
        f"children:{child_artifacts}",
        f"annotations:{annotation_count}",
        f"sem_out/in:{child_artifacts}/{incoming_edges}",
    ]
    return " · ".join(parts)


def _format_node_label(node: Node) -> str:
    name_part = node.name or node.id
    type_label = NODE_TYPE_LABELS.get(node.type, node.type.capitalize())
    return f"{type_label}: {name_part}"


def _node_sort_key(node: Node, info: Optional[AnchorInfo]) -> Tuple:
    order = getattr(node.meta, "order", None) or {}
    position = order.get("position") if isinstance(order.get("position"), int) else None
    key = order.get("key")
    if info:
        anchor_sort = (info.origin or "", info.path or "", info.anchor)
    else:
        anchor_sort = ("", "", node.id)
    return (
        anchor_sort,
        0 if position is not None else 1,
        position if position is not None else 0,
        key or "",
        node.name or "",
        node.id,
    )


def _body_preview(content: object, max_lines: Optional[int] = None) -> List[str]:
    """Create a readable preview of node body content without truncation."""

    if isinstance(content, str):
        lines = content.rstrip().splitlines()
        if not lines:
            return ["(empty body)"]
        return lines

    try:
        text = json.dumps(content, ensure_ascii=False, indent=2)
    except (TypeError, ValueError):
        text = str(content)

    lines = text.splitlines()
    return lines or ["(empty body)"]


def _format_semantic_edge_lines(
    edges: List[GraphEdge], graph: BackboneGraph, incoming: bool
) -> List[str]:
    """Render semantic edges for the detail view."""

    lines: List[str] = []
    sorted_edges = sorted(
        edges,
        key=lambda edge: (
            edge.role or "",
            _node_display_name(graph.nodes.get(edge.from_id if incoming else edge.to_id)),
        ),
    )
    direction = "from" if incoming else "to"
    for edge in sorted_edges:
        counterpart_id = edge.from_id if incoming else edge.to_id
        counterpart_label = _node_display_name(graph.nodes.get(counterpart_id))
        role_text = edge.role or "semantic"
        lines.append(
            f"- {role_text} {direction} {counterpart_label} ({counterpart_id}) [{edge.id}]"
        )
    return lines


def _node_tags(node: Node) -> List[str]:
    """Return the list of tags associated with a node."""

    tags = getattr(node.meta, "tags", None)
    return tags or []


def _node_position(node: Node) -> int:
    """Extract a numeric ordering position from a node meta block."""

    order = getattr(node.meta, "order", None) or {}
    position = order.get("position")
    return position if isinstance(position, int) else 0


def _conversation_node_label(node: Node) -> str:
    role = "message"
    for tag in _node_tags(node):
        if tag.startswith("role:"):
            role = tag.split(":", 1)[1] or role
            break
    preview = _body_preview(node.body.content, max_lines=1)
    snippet = preview[0] if preview else "(empty message)"
    return f"{role.capitalize()}: {snippet}"


def _conversation_render_tree(graph: BackboneGraph) -> TreeModel:
    entries: List[TreeEntry] = []
    nodes = [
        node
        for node in graph.nodes.values()
        if "projection:conversation" in _node_tags(node)
    ]
    if nodes:
        for node in sorted(nodes, key=lambda n: (_node_position(n), n.id)):
            entries.append(
                TreeEntry(
                    entry_id=f"conversation:{node.id}",
                    label=_conversation_node_label(node),
                    node_id=node.id,
                )
            )
    root_entry = TreeEntry(entry_id="group:conversation", label="Conversation", node_id=None)
    root_entry.children.extend(entries)
    return TreeModel(roots=[root_entry])


def _notebook_cell_label(node: Node) -> str:
    cell_type = "cell"
    for tag in _node_tags(node):
        if tag.startswith("cell_type:"):
            cell_type = tag.split(":", 1)[1] or cell_type
            break
    preview = _body_preview(node.body.content, max_lines=1)
    snippet = preview[0] if preview else "(empty cell)"
    return f"{cell_type} cell {node.id} — {snippet}"


def _notebook_container_label(node: Node) -> str:
    hints = getattr(node.meta, "projection_hints", None) or {}
    path = hints.get("path") or "notebook"
    anchor = hints.get("anchor")
    label = f"Notebook: {path}"
    if anchor:
        label = f"{label} ({anchor})"
    return label


def _notebook_render_tree(graph: BackboneGraph) -> TreeModel:
    containers = [
        node
        for node in graph.nodes.values()
        if {"projection:notebook", "provenance:container"}.issubset(set(_node_tags(node)))
    ]
    cell_nodes = {node.id: node for node in graph.nodes.values() if "notebook_cell" in _node_tags(node)}
    children_by_container: Dict[str, List[Node]] = defaultdict(list)
    for edge in graph.edges.values():
        if edge.type != "annotation" or edge.role != "references":
            continue
        child = cell_nodes.get(edge.from_id)
        if child:
            children_by_container[edge.to_id].append(child)

    roots: List[TreeEntry] = []
    for container in sorted(containers, key=lambda n: (n.meta.projection_hints or {}).get("anchor", "")):
        entry = TreeEntry(
            entry_id=f"notebook:{container.id}",
            label=_notebook_container_label(container),
            node_id=container.id,
        )
        for child in sorted(children_by_container.get(container.id, []), key=_node_position):
            entry.children.append(
                TreeEntry(entry_id=f"notebook:cell:{child.id}", label=_notebook_cell_label(child), node_id=child.id)
            )
        roots.append(entry)

    if not roots and cell_nodes:
        fallback_root = TreeEntry(entry_id="group:notebook_cells", label="Notebook cells", node_id=None)
        for cell in sorted(cell_nodes.values(), key=_node_position):
            fallback_root.children.append(
                TreeEntry(entry_id=f"notebook:cell:{cell.id}", label=_notebook_cell_label(cell), node_id=cell.id)
            )
        roots.append(fallback_root)

    if not roots:
        roots.append(TreeEntry(entry_id="group:notebook", label="Notebook (empty)", node_id=None))

    return TreeModel(roots=roots)


class IdentityProjection:
    """Projection that mirrors the existing identity tree view."""

    name = "identity"
    label = "Identity"

    def render_tree(self, graph: BackboneGraph) -> TreeModel:
        return _identity_render_tree(graph)

    def render_detail(self, node_id: str, graph: BackboneGraph) -> str:
        return _identity_render_detail(node_id, graph)


class NodeListProjection:
    """Simple projection that lists every node alphabetically."""

    name = "node_list"
    label = "Node list"

    def render_tree(self, graph: BackboneGraph) -> TreeModel:
        entries = sorted(graph.nodes.values(), key=lambda node: (node.name or "", node.id))
        return TreeModel(
            roots=[TreeEntry(entry_id=f"node:{node.id}", label=_format_node_label(node), node_id=node.id) for node in entries]
        )

    def render_detail(self, node_id: str, graph: BackboneGraph) -> str:
        return _identity_render_detail(node_id, graph)


class ConversationProjection:
    """Projection that surfaces conversation messages sequentially."""

    name = "conversation"
    label = "Conversation"

    def render_tree(self, graph: BackboneGraph) -> TreeModel:
        return _conversation_render_tree(graph)

    def render_detail(self, node_id: str, graph: BackboneGraph) -> str:
        return _identity_render_detail(node_id, graph)


class NotebookProjection:
    """Projection focused on notebook sessions."""

    name = "notebook"
    label = "Notebook"

    def render_tree(self, graph: BackboneGraph) -> TreeModel:
        return _notebook_render_tree(graph)

    def render_detail(self, node_id: str, graph: BackboneGraph) -> str:
        return _identity_render_detail(node_id, graph)


projection_registry = ProjectionRegistry(
    [IdentityProjection, NodeListProjection, ConversationProjection, NotebookProjection]
)


def render_tree(graph: BackboneGraph) -> TreeModel:
    return projection_registry.get(None).render_tree(graph)


def render_detail(node_id: str, graph: BackboneGraph) -> str:
    return projection_registry.get(None).render_detail(node_id, graph)
