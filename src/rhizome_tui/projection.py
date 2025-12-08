"""Minimal TUI projection helpers and registry."""

from __future__ import annotations

from collections import defaultdict
import json
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Protocol, Set, Tuple, Type, Union

from rhizome.graph import BackboneGraph, GraphEdge
from rhizome.nodes import Node
from rhizome.projection.identity_warnings import (
    AnchorInfo,
    ProjectionWarning,
    build_identity_lookup,
    collect_annotation_targets,
    derive_anchor_info,
    identity_projection_warnings,
)
from rhizome.task_templates import TaskTemplate, TemplateSection, discover_task_templates
from rhizome_tui.substrate import (
    DetailDocument,
    DetailField,
    DetailSection,
    FilterDefinition,
    FilterState,
)


def _detail_to_text(detail: object) -> str:
    if isinstance(detail, DetailDocument):
        return detail.render_text()
    if isinstance(detail, DetailSection):
        return DetailDocument(sections=[detail]).render_text()
    return str(detail)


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
    group: Optional[str]

    def render_tree(self, graph: BackboneGraph) -> TreeModel:
        ...

    def render_detail(self, node_id: str, graph: BackboneGraph) -> str:
        ...

    def filters(self, graph: BackboneGraph) -> Optional[FilterState]:
        ...

    def help(self) -> Optional[List[str]]:
        ...


class ProjectionRegistry:
    """Maintain an ordered registry of projection providers."""

    def __init__(self, projections: List[Type[Projection]]) -> None:
        if not projections:
            raise ValueError("projection registry requires at least one projection")
        self._order: List[str] = []
        self._by_name: Dict[str, Type[Projection]] = {}
        self._groups: Dict[str, Optional[str]] = {}
        for proj in projections:
            self.register(proj)

    def names(self) -> List[str]:
        return list(self._order)

    def default_name(self) -> str:
        return self._order[0]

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

    def register(self, projection: Type[Projection], *, after: Optional[str] = None) -> None:
        if projection.name in self._by_name:
            raise ValueError(f"projection {projection.name} already registered")
        if after is None or after not in self._order:
            self._order.append(projection.name)
        else:
            idx = self._order.index(after) + 1
            self._order.insert(idx, projection.name)
        self._by_name[projection.name] = projection
        self._groups[projection.name] = getattr(projection, "group", None)

    def descriptors(self) -> List[Dict[str, Optional[str]]]:
        """Expose projection metadata for help overlays and lens selection."""

        return [
            {
                "name": name,
                "label": getattr(self._by_name[name], "label", name),
                "group": self._groups.get(name),
            }
            for name in self._order
        ]


def _identity_render_tree(graph: BackboneGraph) -> TreeModel:
    """Build a deterministic tree of anchor nodes + attachments."""

    identity_lookup = build_identity_lookup(graph)
    semantic_outgoing, semantic_incoming = _group_semantic_edges(graph)

    anchor_info_by_node: Dict[str, AnchorInfo] = {
        node_id: derive_anchor_info(node, identity_lookup)
        for node_id, node in graph.nodes.items()
    }

    annotation_targets = collect_annotation_targets(graph, identity_lookup)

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
    """Render a structured detail view for a single node."""

    node = graph.nodes.get(node_id)
    if node is None:
        return f"node {node_id} not found"

    outgoing_edges_map, incoming_edges_map = _group_semantic_edges(graph)
    identity_lookup = build_identity_lookup(graph)
    annotation_targets = collect_annotation_targets(graph, identity_lookup)
    attached_annotations = annotation_targets.get(node.id, [])
    incoming_list = incoming_edges_map.get(node.id, [])
    outgoing_list = outgoing_edges_map.get(node.id, [])
    anchor_info = derive_anchor_info(node, identity_lookup)

    header = f"{node.name or node.id} [{node.type}]"
    identity_fields: List[DetailField] = [DetailField("id", node.id)]
    if node.meta.tags:
        identity_fields.append(DetailField("tags", ", ".join(node.meta.tags)))
    if node.meta.role:
        identity_fields.append(DetailField("role", node.meta.role))
    if node.meta.state:
        identity_fields.append(DetailField("state", node.meta.state))
    if node.meta.thread:
        identity_fields.append(DetailField("thread", node.meta.thread))

    hint_fields: List[DetailField] = []
    if node.meta.projection_hints:
        for key, value in sorted(node.meta.projection_hints.items()):
            hint_fields.append(DetailField(key, str(value)))

    anchor_section = DetailSection(
        title="anchor context",
        fields=[
            DetailField("anchor", anchor_info.anchor),
            DetailField("origin", anchor_info.origin or "(missing)"),
            DetailField("path", anchor_info.path or "(missing)"),
            DetailField("semantic children", str(len(outgoing_list))),
            DetailField("semantic parents", str(len(incoming_list))),
            DetailField("annotations", str(len(attached_annotations))),
        ],
    )

    warnings = identity_projection_warnings(graph)
    warning_section = DetailSection(
        title="warnings",
        body="\n".join(_format_warning_lines(warnings)) if warnings else "  (none)",
    )

    preview_label = "definition text" if node.type == "definition" else "body preview"
    preview_lines = _body_preview(
        node.body.content, max_lines=10 if node.type == "definition" else 5
    )
    body_section = DetailSection(
        title=preview_label,
        fields=[DetailField("body format", node.body.format)],
        body="\n".join(preview_lines),
    )

    incoming_section = DetailSection(
        title="incoming semantic edges",
        body="\n".join(_format_semantic_edge_lines(incoming_list, graph, incoming=True))
        if incoming_list
        else "  (none)",
    )
    outgoing_section = DetailSection(
        title="outgoing semantic edges",
        body="\n".join(_format_semantic_edge_lines(outgoing_list, graph, incoming=False))
        if outgoing_list
        else "  (none)",
    )
    annotation_body = (
        "\n".join(f"- {_format_node_label(annotation)}" for annotation in sorted(attached_annotations, key=lambda n: (n.name or n.id)))
        if attached_annotations
        else "  (none)"
    )
    annotation_section = DetailSection(
        title="annotations",
        body=annotation_body,
    )

    sections: List[DetailSection] = [
        DetailSection(title="identity", fields=identity_fields),
        anchor_section,
        warning_section,
        body_section,
        incoming_section,
        outgoing_section,
        annotation_section,
    ]

    if hint_fields:
        sections.insert(1, DetailSection(title="projection hints", fields=hint_fields))

    return DetailDocument(header=header, sections=sections)


def _format_warning_lines(warnings: List[ProjectionWarning]) -> List[str]:
    lines: List[str] = []
    for warning in warnings:
        lines.append(f"- {warning.message}")
        if warning.event_refs:
            events_line = ", ".join(ref.label() for ref in warning.event_refs)
            lines.append(f"  events: {events_line}")
            for ref in warning.event_refs:
                detail = ref.detail()
                if detail:
                    lines.append(f"    {detail}")
        if warning.reference:
            lines.append(f"  -> see {warning.reference}")
    return lines



def _conversation_role(node: Node) -> Optional[str]:
    """Return the role tag assigned to a conversation node, if available."""

    if node.meta.role:
        return node.meta.role
    for tag in _node_tags(node):
        if tag.startswith("role:"):
            _, _, value = tag.partition(":")
            if value:
                return value
    return None


def _conversation_context_lines(
    node: Node,
    graph: BackboneGraph,
    incoming_edges: List[GraphEdge],
    outgoing_edges: List[GraphEdge],
) -> List[str]:
    """Render conversation-specific metadata for the detail pane."""

    details: List[str] = []
    role = _conversation_role(node)
    if role:
        details.append(f"  role: {role}")
    order = getattr(node.meta, "order", None) or {}
    position = order.get("position")
    if isinstance(position, int):
        details.append(f"  projection order: {position}")
    if node.meta.created:
        details.append(f"  created: {node.meta.created}")
    event_id = graph.node_event_ids.get(node.id)
    if event_id:
        source_path, line_number = graph.event_locations.get(event_id, (None, None))
        label = event_id
        if source_path:
            location = source_path
            if line_number is not None:
                location = f"{location}:{line_number}"
            label = f"{label} ({location})"
        details.append(f"  event: {label}")

    previous_nodes: List[str] = []
    for edge in incoming_edges:
        counterpart = graph.nodes.get(edge.from_id)
        label = _conversation_role(counterpart) or _node_display_name(counterpart)
        previous_nodes.append(f"{label} ({edge.from_id})")
    if previous_nodes:
        details.append(f"  previous message: {', '.join(previous_nodes)}")

    next_nodes: List[str] = []
    for edge in outgoing_edges:
        counterpart = graph.nodes.get(edge.to_id)
        label = _conversation_role(counterpart) or _node_display_name(counterpart)
        next_nodes.append(f"{label} ({edge.to_id})")
    if next_nodes:
        details.append(f"  next message: {', '.join(next_nodes)}")

    projection_sources: Set[str] = set()
    for edge in incoming_edges + outgoing_edges:
        projection = edge.projection
        if projection and isinstance(projection, dict):
            source = projection.get("projection_source")
            if isinstance(source, str):
                projection_sources.add(source)
    for source in sorted(projection_sources):
        details.append(f"  projection source: {source}")

    if not details:
        return []
    return ["conversation context:"] + details


def _conversation_render_detail(node_id: str, graph: BackboneGraph) -> str:
    """Enhance the identity detail view with conversation metadata."""

    base_detail = _identity_render_detail(node_id, graph)
    node = graph.nodes.get(node_id)
    if node is None or "projection:conversation" not in _node_tags(node):
        return _detail_to_text(base_detail)

    outgoing_edges_map, incoming_edges_map = _group_semantic_edges(graph)
    context_lines = _conversation_context_lines(
        node,
        graph,
        incoming_edges_map.get(node_id, []),
        outgoing_edges_map.get(node_id, []),
    )
    if not context_lines:
        return _detail_to_text(base_detail)
    return _detail_to_text(base_detail) + "\n\n" + "\n".join(context_lines)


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
        attachments, key=lambda n: _node_sort_key(n, derive_anchor_info(n, identity_lookup))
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
    group: Optional[str] = "Core"

    def render_tree(self, graph: BackboneGraph) -> TreeModel:
        return _identity_render_tree(graph)

    def render_detail(self, node_id: str, graph: BackboneGraph) -> str:
        return _identity_render_detail(node_id, graph)

    def filters(self, graph: BackboneGraph) -> Optional[FilterState]:
        return FilterState(
            [
                FilterDefinition(
                    name="hide-definitions",
                    label="Hide definitions",
                    predicate=lambda node: node.type == "definition",
                    mode="exclude",
                    default_active=False,
                    group="Types",
                ),
                FilterDefinition(
                    name="hide-instances",
                    label="Hide instances",
                    predicate=lambda node: node.type == "instance",
                    mode="exclude",
                    default_active=False,
                    group="Types",
                ),
                FilterDefinition(
                    name="hide-annotations",
                    label="Hide annotations",
                    predicate=lambda node: node.type == "annotation",
                    mode="exclude",
                    default_active=False,
                    group="Types",
                ),
            ]
        )

    def help(self) -> Optional[List[str]]:
        return ["Filters: hide definitions/instances/annotations; tab cycles focus; p cycles projections."]


class NodeListProjection:
    """Simple projection that lists every node alphabetically."""

    name = "node_list"
    label = "Node list"
    group: Optional[str] = "Core"

    def render_tree(self, graph: BackboneGraph) -> TreeModel:
        entries = sorted(graph.nodes.values(), key=lambda node: (node.name or "", node.id))
        return TreeModel(
            roots=[TreeEntry(entry_id=f"node:{node.id}", label=_format_node_label(node), node_id=node.id) for node in entries]
        )

    def render_detail(self, node_id: str, graph: BackboneGraph) -> str:
        return _identity_render_detail(node_id, graph)

    def filters(self, graph: BackboneGraph) -> Optional[FilterState]:
        return IdentityProjection().filters(graph)

    def help(self) -> Optional[List[str]]:
        return ["Node list: sorted alphabetically; filters inherited from Identity."]


class ConversationProjection:
    """Projection that surfaces conversation messages sequentially."""

    name = "conversation"
    label = "Conversation"
    group: Optional[str] = "Lenses"

    def render_tree(self, graph: BackboneGraph) -> TreeModel:
        return _conversation_render_tree(graph)

    def render_detail(self, node_id: str, graph: BackboneGraph) -> str:
        return _conversation_render_detail(node_id, graph)

    def filters(self, graph: BackboneGraph) -> Optional[FilterState]:
        return IdentityProjection().filters(graph)

    def help(self) -> Optional[List[str]]:
        return ["Conversation: tree orders messages sequentially; filters mirror Identity."]


class NotebookProjection:
    """Projection focused on notebook sessions."""

    name = "notebook"
    label = "Notebook"
    group: Optional[str] = "Lenses"

    def render_tree(self, graph: BackboneGraph) -> TreeModel:
        return _notebook_render_tree(graph)

    def render_detail(self, node_id: str, graph: BackboneGraph) -> str:
        return _identity_render_detail(node_id, graph)

    def filters(self, graph: BackboneGraph) -> Optional[FilterState]:
        return IdentityProjection().filters(graph)

    def help(self) -> Optional[List[str]]:
        return ["Notebook: groups by container; filters mirror Identity."]


def _task_template_snapshot() -> List[TaskTemplate]:
    return sorted(discover_task_templates(), key=lambda template: template.id)


def _metadata_value_summary(value: Union[str, List[str]]) -> str:
    if isinstance(value, list):
        return ", ".join(value)
    return value


def _task_template_label(template: TaskTemplate) -> str:
    label_parts = [template.title]
    extras: List[str] = []

    category = template.metadata.get("Category")
    if category:
        extras.append(f"Category: {_metadata_value_summary(category)}")
    if template.status:
        extras.append(f"Status: {template.status}")

    if extras:
        label_parts.append(" | ".join(extras))

    label_parts.append(template.id)
    return " — ".join(label_parts)


def _render_metadata(metadata: Dict[str, Union[str, List[str]]]) -> List[str]:
    lines: List[str] = []
    for key in sorted(metadata):
        value = metadata[key]
        if isinstance(value, list):
            lines.append(f"  {key}:")
            for item in value:
                lines.append(f"    - {item}")
        else:
            lines.append(f"  {key}: {value}")
    return lines


def _render_sections(sections: List[TemplateSection]) -> List[str]:
    lines: List[str] = []
    for section in sections:
        lines.append(f"  {section.name} [{section.canonical_name}]:")
        for section_line in section.content.splitlines():
            lines.append(f"    {section_line}")
    return lines


def _task_template_detail(template: TaskTemplate) -> str:
    lines = [
        template.title,
        f"id: {template.id}",
        f"path: {template.path}",
    ]
    if template.status:
        lines.append(f"status: {template.status}")

    if template.metadata:
        lines.append("")
        lines.append("metadata:")
        lines.extend(_render_metadata(template.metadata))

    if template.sections:
        lines.append("")
        lines.append("sections:")
        lines.extend(_render_sections(template.sections))

    return "\n".join(lines)


def _task_kind(node: Node) -> str:
    content = node.body.content
    if isinstance(content, dict):
        kind = content.get("kind")
        if isinstance(kind, str):
            return kind
    if node.meta.tags:
        return node.meta.tags[0]
    return node.type


def _task_payload(node: Node) -> Dict[str, object]:
    content = node.body.content
    if isinstance(content, dict):
        summary = content.get("template_summary")
        if isinstance(summary, dict):
            return summary
        node_payload = content.get("node")
        if isinstance(node_payload, dict):
            return node_payload
    return {}


def _task_edge_types(graph: BackboneGraph) -> Dict[str, Set[str]]:
    edge_types: Dict[str, Set[str]] = defaultdict(set)
    for edge in graph.edges.values():
        edge_types[edge.from_id].add(edge.type)
        edge_types[edge.to_id].add(edge.type)
    return edge_types


def _task_entry_label(node: Node, edge_types: Set[str]) -> str:
    kind = _task_kind(node)
    prefix = {"template": "📄", "instance": "🧩", "capability": "◇"}.get(kind, "•")
    suffix = f" [{', '.join(sorted(edge_types))}]" if edge_types else ""
    return f"{prefix} {node.name or node.id}{suffix}"


def _task_identity_section(node: Node, kind: str, payload: Dict[str, object]) -> DetailSection:
    identity = payload.get("identity") if isinstance(payload, dict) else None
    fields = [
        DetailField("id", node.id),
        DetailField("kind", kind),
        DetailField("node type", node.type),
    ]
    if isinstance(identity, dict):
        human_title = identity.get("human_title")
        file_id = identity.get("file_id")
        uuid = identity.get("stable_uuid")
        if isinstance(human_title, str):
            fields.append(DetailField("title", human_title))
        if isinstance(file_id, str):
            fields.append(DetailField("file id", file_id))
        if isinstance(uuid, str):
            fields.append(DetailField("stable uuid", uuid))
    return DetailSection(title="Identity", fields=fields)


def _task_capabilities_section(payload: Dict[str, object]) -> DetailSection:
    caps = payload.get("capabilities") if isinstance(payload, dict) else None
    lines: List[str] = []
    if isinstance(caps, list):
        for entry in caps:
            if not isinstance(entry, dict):
                continue
            cap_id = entry.get("id")
            cap_name = entry.get("name")
            introduced_by = entry.get("introduced_by")
            intro_title: Optional[str] = None
            if isinstance(introduced_by, dict):
                identity = introduced_by.get("identity")
                if isinstance(identity, dict):
                    intro_title = identity.get("human_title") or identity.get("file_id")
            parts = [cap_name or cap_id or "(unknown capability)"]
            if cap_id and cap_name and cap_id != cap_name:
                parts.append(f"[{cap_id}]")
            if intro_title:
                parts.append(f"introduced by {intro_title}")
            lines.append(" - " + " ".join(parts))
    body = "\n".join(lines) if lines else None
    return DetailSection(title="Capabilities", body=body)


def _task_dependencies_section(payload: Dict[str, object]) -> DetailSection:
    deps = payload.get("dependencies") if isinstance(payload, dict) else None
    lines: List[str] = []
    if isinstance(deps, list):
        for dep in deps:
            if not isinstance(dep, dict):
                continue
            dep_type = dep.get("type") if isinstance(dep.get("type"), str) else "depends_on"
            description = dep.get("description") if isinstance(dep.get("description"), str) else None
            target = dep.get("target")
            label = "(unknown target)"
            if isinstance(target, dict):
                ident = target.get("identity")
                if isinstance(ident, dict):
                    label = ident.get("human_title") or ident.get("file_id") or label
            if description:
                lines.append(f"{dep_type} -> {label} ({description})")
            else:
                lines.append(f"{dep_type} -> {label}")
    body = "\n".join(lines) if lines else None
    return DetailSection(title="Dependencies", body=body)


def _task_lifecycle_section(payload: Dict[str, object]) -> DetailSection:
    lifecycle = payload.get("lifecycle") if isinstance(payload, dict) else None
    fields: List[DetailField] = []
    if isinstance(lifecycle, dict):
        state = lifecycle.get("state")
        progress = lifecycle.get("progress_count")
        if state is not None:
            fields.append(DetailField("state", str(state)))
        if progress is not None:
            fields.append(DetailField("progress_count", str(progress)))
    return DetailSection(title="Lifecycle", fields=fields)


def _task_anchors_section(payload: Dict[str, object]) -> DetailSection:
    anchors = payload.get("anchors") if isinstance(payload, dict) else None
    lines: List[str] = []
    if isinstance(anchors, list):
        for anchor in anchors:
            if not isinstance(anchor, dict):
                continue
            origin = anchor.get("origin") or "(unknown origin)"
            path = anchor.get("path") or "(unknown path)"
            section = anchor.get("section")
            suffix = f"#{section}" if section else ""
            lines.append(f"{origin}: {path}{suffix}")
    body = "\n".join(lines) if lines else None
    return DetailSection(title="Anchors", body=body)


def _task_provenance_section(payload: Dict[str, object]) -> DetailSection:
    projection = payload.get("projection") if isinstance(payload, dict) else None
    meta = payload.get("meta") if isinstance(payload, dict) else None
    fields: List[DetailField] = []
    if isinstance(projection, dict):
        origin = projection.get("origin")
        path = projection.get("path")
        if isinstance(origin, str):
            fields.append(DetailField("projection origin", origin))
        if isinstance(path, str):
            fields.append(DetailField("projection path", path))
    if isinstance(meta, dict):
        schema_version = meta.get("schema_version")
        generated_at = meta.get("generated_at")
        if isinstance(schema_version, str):
            fields.append(DetailField("schema_version", schema_version))
        if isinstance(generated_at, str):
            fields.append(DetailField("generated_at", generated_at))
    return DetailSection(title="Provenance", fields=fields)


def _task_edges_section(node_id: str, graph: BackboneGraph) -> DetailSection:
    outgoing: Dict[str, List[str]] = defaultdict(list)
    incoming: Dict[str, List[str]] = defaultdict(list)
    for edge in graph.edges.values():
        if edge.from_id == node_id:
            outgoing[edge.type].append(edge.to_id)
        if edge.to_id == node_id:
            incoming[edge.type].append(edge.from_id)
    lines: List[str] = ["outgoing:"]
    if outgoing:
        for edge_type in sorted(outgoing):
            targets = ", ".join(sorted(outgoing[edge_type]))
            lines.append(f"- {edge_type}: {targets}")
    else:
        lines.append("  (none)")
    lines.append("incoming:")
    if incoming:
        for edge_type in sorted(incoming):
            sources = ", ".join(sorted(incoming[edge_type]))
            lines.append(f"- {edge_type}: {sources}")
    else:
        lines.append("  (none)")
    return DetailSection(title="Graph edges", body="\n".join(lines))


class TaskGraphProjection:
    """Projection that renders task graph artifacts as a lens."""

    name = "task_graph"
    label = "Task Graph"
    group: Optional[str] = "Lenses"

    def render_tree(self, graph: BackboneGraph) -> TreeModel:
        edge_types = _task_edge_types(graph)
        groups = [("template", "Templates"), ("instance", "Instances"), ("capability", "Capabilities")]
        roots: List[TreeEntry] = []
        for kind, label in groups:
            nodes = [node for node in graph.nodes.values() if _task_kind(node) == kind]
            if not nodes:
                continue
            children = [
                TreeEntry(
                    entry_id=f"task:{node.id}",
                    label=_task_entry_label(node, edge_types.get(node.id, set())),
                    node_id=node.id,
                )
                for node in sorted(nodes, key=lambda n: n.id)
            ]
            roots.append(TreeEntry(entry_id=f"group:{kind}", label=f"{label} ({len(children)})", node_id=None, children=children))
        return TreeModel(roots=roots)

    def render_detail(self, node_id: str, graph: BackboneGraph) -> DetailDocument | str:
        node = graph.nodes.get(node_id)
        if node is None:
            return f"node {node_id} not found"
        kind = _task_kind(node)
        payload = _task_payload(node)
        sections = [
            _task_identity_section(node, kind, payload),
            _task_capabilities_section(payload),
            _task_dependencies_section(payload),
            _task_lifecycle_section(payload),
            _task_anchors_section(payload),
            _task_provenance_section(payload),
            _task_edges_section(node_id, graph),
        ]
        return DetailDocument(header=f"{node.name or node.id} [{kind}]", sections=sections)

    def filters(self, graph: BackboneGraph) -> Optional[FilterState]:
        edge_types = _task_edge_types(graph)
        filters = [
            FilterDefinition(
                name="hide_templates",
                label="Hide templates",
                predicate=lambda node: _task_kind(node) == "template",
                mode="exclude",
                default_active=False,
                group="Node types",
            ),
            FilterDefinition(
                name="hide_instances",
                label="Hide instances",
                predicate=lambda node: _task_kind(node) == "instance",
                mode="exclude",
                default_active=False,
                group="Node types",
            ),
            FilterDefinition(
                name="hide_capabilities",
                label="Hide capabilities",
                predicate=lambda node: _task_kind(node) == "capability",
                mode="exclude",
                default_active=False,
                group="Node types",
            ),
            FilterDefinition(
                name="edge_depends_on",
                label="Only nodes with depends_on edges",
                predicate=lambda node, edge_types=edge_types: "depends_on" in edge_types.get(node.id, set()),
                mode="include",
                default_active=False,
                group="Edge types",
            ),
            FilterDefinition(
                name="edge_enables",
                label="Only nodes with enables edges",
                predicate=lambda node, edge_types=edge_types: "enables" in edge_types.get(node.id, set()),
                mode="include",
                default_active=False,
                group="Edge types",
            ),
            FilterDefinition(
                name="edge_instantiates",
                label="Only nodes with instantiates edges",
                predicate=lambda node, edge_types=edge_types: "instantiates" in edge_types.get(node.id, set()),
                mode="include",
                default_active=False,
                group="Edge types",
            ),
        ]
        return FilterState(filters)

    def help(self) -> Optional[List[str]]:
        return [
            "Task graph lens groups templates, instances, and capabilities with deterministic id ordering.",
            "Edge filters (depends_on/enables/instantiates) act as includes; combine to narrow the view.",
            "Detail pane shows anchors, provenance, lifecycle, and edge neighbors; capability data is enriched when present.",
        ]


class TaskTemplateProjection:
    name = "task_templates"
    label = "Task Templates"
    group: Optional[str] = "Lenses"

    def render_tree(self, graph: BackboneGraph) -> TreeModel:
        templates = _task_template_snapshot()
        children = [
            TreeEntry(
                entry_id=f"task:{template.id}",
                label=_task_template_label(template),
                node_id=template.id,
            )
            for template in templates
        ]
        root = TreeEntry(entry_id="group:task-templates", label="Task Templates", node_id=None, children=children)
        return TreeModel(roots=[root])

    def render_detail(self, node_id: str, graph: BackboneGraph) -> str:
        templates = {template.id: template for template in _task_template_snapshot()}
        template = templates.get(node_id)
        if template is None:
            return f"task template {node_id} not found"
        return _task_template_detail(template)


projection_registry = ProjectionRegistry(
    [
        IdentityProjection,
        NodeListProjection,
        ConversationProjection,
        NotebookProjection,
        TaskGraphProjection,
        TaskTemplateProjection,
    ]
)


def render_tree(graph: BackboneGraph) -> TreeModel:
    return projection_registry.get(None).render_tree(graph)


def render_detail(node_id: str, graph: BackboneGraph) -> str:
    detail = projection_registry.get(None).render_detail(node_id, graph)
    return _detail_to_text(detail)
