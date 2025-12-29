"""Text-first viewer for BackboneGraph, events, and bundles."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from typing import Dict, Iterable, List, Optional, Sequence, Tuple, cast

from .bundles import Bundle
from .canonical_snapshot import CANONICAL_VERSION, snapshot_identity
from .snapshot import snapshot_dict
from .event_log import EventLogEntry, deterministic_events
from .graph import BackboneGraph, deterministic_edges, deterministic_nodes
from .nodes import Node


def _order_parts(order: Optional[Dict[str, object]]) -> List[str]:
    """Return printable order components in a deterministic order."""

    if not isinstance(order, dict):
        return []
    parts: List[str] = []
    position = order.get("position")
    key = order.get("key")
    if isinstance(position, int):
        parts.append(f"pos={position}")
    if isinstance(key, str):
        parts.append(f"key={key}")
    return parts


def _annotation_sort_key(view: AnnotationView) -> Tuple[int, int, int, str, str]:
    """Sort annotations by position, then key, then id."""

    position: Optional[int] = None
    key: Optional[str] = None
    if isinstance(view.order, dict):
        pos_raw = view.order.get("position")
        key_raw = view.order.get("key")
        position = pos_raw if isinstance(pos_raw, int) else None
        key = key_raw if isinstance(key_raw, str) else None

    return (
        0 if position is not None else 1,
        position if position is not None else 0,
        0 if key is not None else 1,
        key or "",
        view.annotation_id,
    )


def _build_annotation_view(annotation: Node, target_id: str, *, role: Optional[str], path: Optional[str]) -> AnnotationView:
    """Construct a view model for a single annotation attachment."""

    return AnnotationView(
        annotation_id=annotation.id,
        target_id=target_id,
        name=annotation.name,
        node_type=annotation.type,
        attachment_role=role,
        annotation_role=annotation.meta.role,
        state=annotation.meta.state,
        thread=annotation.meta.thread,
        order=annotation.meta.order,
        projection_hints=annotation.meta.projection_hints,
        path=path,
        tags=list(annotation.meta.tags),
        body_format=annotation.body.format,
    )


def _collect_annotations_by_target(graph: BackboneGraph) -> Dict[str, List[AnnotationView]]:
    """Group annotations by their target node id with deterministic ordering."""

    annotation_nodes = {nid: node for nid, node in graph.nodes.items() if node.type == "annotation"}
    attachment_state: Dict[Tuple[str, str, str], Dict[str, object]] = {}

    # Start from embedded annotation edges to pick up paths.
    for annotation_id, annotation in annotation_nodes.items():
        for embedded in annotation.semantic.edges:
            if embedded.kind != "annotation":
                continue
            if embedded.to not in graph.nodes:
                continue
            key = (annotation_id, embedded.to, embedded.path or "")
            attachment_state[key] = {
                "annotation": annotation,
                "target": embedded.to,
                "role": embedded.role,
                "path": embedded.path,
            }

    # Fold in explicit annotation edges emitted as events, preferring their roles.
    for _, edge in deterministic_edges(graph):
        if edge.type != "annotation":
            continue
        annotation = annotation_nodes.get(edge.from_id)
        if annotation is None or edge.to_id not in graph.nodes:
            continue
        existing_key = next((key for key in attachment_state if key[0] == edge.from_id and key[1] == edge.to_id), None)
        key = existing_key or (edge.from_id, edge.to_id, "")
        state = attachment_state.get(key)
        if state is None:
            attachment_state[key] = {"annotation": annotation, "target": edge.to_id, "role": edge.role, "path": None}
        else:
            if edge.role and not state.get("role"):
                state["role"] = edge.role

    grouped: Dict[str, List[AnnotationView]] = {}
    for _key, state in sorted(attachment_state.items()):
        annotation = cast(Node, state["annotation"])
        target = cast(str, state["target"])
        role = state.get("role") if isinstance(state.get("role"), str) else None
        path = state.get("path") if isinstance(state.get("path"), str) else None
        view = _build_annotation_view(annotation, target, role=role, path=path)
        grouped.setdefault(target, []).append(view)

    for items in grouped.values():
        items.sort(key=_annotation_sort_key)

    return grouped


def _annotation_to_mapping(view: AnnotationView) -> Dict[str, object]:
    """Convert an AnnotationView to a serializable mapping."""

    data: Dict[str, object] = {
        "id": view.annotation_id,
        "target": view.target_id,
        "type": view.node_type,
        "tags": list(view.tags),
        "body_format": view.body_format,
    }
    if view.name is not None:
        data["name"] = view.name
    if view.attachment_role is not None:
        data["role"] = view.attachment_role
    if view.annotation_role is not None:
        data["annotation_role"] = view.annotation_role
    if view.state is not None:
        data["state"] = view.state
    if view.thread is not None:
        data["thread"] = view.thread
    if view.order is not None:
        data["order"] = view.order
    if view.projection_hints:
        data["projection_hints"] = view.projection_hints
    if view.path is not None:
        data["path"] = view.path
    return data


@dataclass(frozen=True)
class AnnotationView:
    """Lightweight view of an annotation attachment."""

    annotation_id: str
    target_id: str
    name: Optional[str]
    node_type: str
    attachment_role: Optional[str]
    annotation_role: Optional[str]
    state: Optional[str]
    thread: Optional[str]
    order: Optional[Dict[str, object]]
    projection_hints: Optional[Dict[str, Optional[str]]]
    path: Optional[str]
    tags: Sequence[str]
    body_format: str


def view_graph(graph: BackboneGraph, show_cell_outputs: bool = False, show_projection: bool = False) -> str:
    """Render a deterministic text view of the graph."""
    lines: List[str] = []
    node_items = deterministic_nodes(graph)
    edge_items = deterministic_edges(graph)
    annotations_by_target = _collect_annotations_by_target(graph)

    lines.append(f"Nodes ({len(node_items)}):")
    for node_id, node in node_items:
        name_part = f" name={node.name}" if node.name else ""
        lines.append(f"- {node_id} [{node.type}]{name_part}")
        lines.extend(_format_cell_details(node, show_cell_outputs))
        node_annotations = annotations_by_target.get(node_id, [])
        if node_annotations:
            lines.append(f"  Annotations ({len(node_annotations)}):")
            for annotation in node_annotations:
                name_annotation = f" name={annotation.name}" if annotation.name else ""
                role_part = f" role={annotation.attachment_role}" if annotation.attachment_role else ""
                annotation_role = f" annotation_role={annotation.annotation_role}" if annotation.annotation_role else ""
                state_part = f" state={annotation.state}" if annotation.state else ""
                thread_part = f" thread={annotation.thread}" if annotation.thread else ""
                path_part = f" path={annotation.path}" if annotation.path else ""
                order_components = _order_parts(annotation.order)
                order_part = f" order={'/'.join(order_components)}" if order_components else ""
                projection_part = ""
                if show_projection and annotation.projection_hints:
                    parts = []
                    if isinstance(annotation.projection_hints, dict):
                        for key in ("source", "path", "anchor", "uuid", "slug"):
                            val = annotation.projection_hints.get(key)
                            if val:
                                parts.append(f"{key}={val}")
                    projection_part = f" projection=({', '.join(parts)})" if parts else ""
                lines.append(
                    f"  - {annotation.annotation_id} [{annotation.node_type}]"
                    f"{name_annotation}{role_part}{annotation_role}{state_part}{thread_part}{path_part}{order_part}{projection_part}"
                )

    lines.append(f"Edges ({len(edge_items)}):")
    for edge_id, edge in edge_items:
        role_part = f" role={edge.role}" if edge.role else ""
        projection_part = ""
        if show_projection and getattr(edge, "projection", None):
            projection_part = f" projection={json.dumps(edge.projection, sort_keys=True, ensure_ascii=False)}"
        lines.append(f"- {edge_id}: {edge.from_id} -> {edge.to_id} [{edge.type}]{role_part}{projection_part}")

    return "\n".join(lines)


def view_graph_dot(graph: BackboneGraph, show_projection: bool = False) -> str:
    """Render a DOT representation of the graph."""
    lines: List[str] = ["digraph rhizome {", '  rankdir="LR";']
    node_items = deterministic_nodes(graph)
    edge_items = deterministic_edges(graph)
    annotation_nodes = {node_id for node_id, node in node_items if node.type == "annotation"}
    annotations_by_target = _collect_annotations_by_target(graph)
    annotation_lookup = {(item.annotation_id, item.target_id): item for items in annotations_by_target.values() for item in items}

    for node_id, node in node_items:
        attrs = _dot_attrs_for_node(node_id, node)
        lines.append(f'  "{node_id}" [{attrs}];')
    for _edge_id, edge in edge_items:
        annotation_view = annotation_lookup.get((edge.from_id, edge.to_id))
        label_parts = [edge.role or edge.type]
        if annotation_view and annotation_view.path:
            label_parts.append(annotation_view.path)
        order_parts = _order_parts(annotation_view.order) if annotation_view else []
        if order_parts:
            label_parts.append("/".join(order_parts))
        if show_projection and edge.projection:
            projection_bits = []
            if isinstance(edge.projection, dict):
                for key in ("source", "path", "anchor", "slug", "uuid"):
                    val = edge.projection.get(key)
                    if val:
                        projection_bits.append(f"{key}={val}")
            if projection_bits:
                label_parts.append(f"projection({';'.join(projection_bits)})")
        label = " | ".join(part for part in label_parts if part)
        attributes = [f'label="{label}"']
        if edge.type == "annotation" or edge.from_id in annotation_nodes:
            attributes.append('style="dashed"')
            attributes.append('color="gray50"')
        lines.append(f'  "{edge.from_id}" -> "{edge.to_id}" [{" ".join(attributes)}];')
    lines.extend(_dot_legend_cluster())
    lines.append("}")
    return "\n".join(lines)


def view_events(events: Iterable[EventLogEntry]) -> str:
    """Render a deterministic text view of events."""
    items = deterministic_events(events)
    lines: List[str] = [f"Events ({len(items)}):"]
    for event in items:
        actor_part = f" actor={event.actor}" if event.actor else ""
        context_part = f" context={event.context}" if event.context else ""
        metadata_part = ""
        if event.metadata:
            metadata_part = f" metadata={json.dumps(event.metadata, sort_keys=True, ensure_ascii=False)}"
        lines.append(f"- {event.ts} {event.type} id={event.id}{actor_part}{context_part}{metadata_part}")
    return "\n".join(lines)


def view_bundle(bundle: Bundle) -> str:
    """Render a deterministic text summary of a bundle."""
    name_part = f" name={bundle.name}" if bundle.name else ""
    lines: List[str] = [f"Bundle {bundle.id}{name_part}"]
    lines.append(f"Nodes ({len(bundle.nodes)}):")
    for node_id in sorted(bundle.nodes):
        lines.append(f"- {node_id}")
    lines.append(f"Edges ({len(bundle.edges)}):")
    for edge_id in sorted(bundle.edges):
        lines.append(f"- {edge_id}")
    lines.append(f"Events ({len(bundle.events)}):")
    for event_id in sorted(bundle.events):
        lines.append(f"- {event_id}")
    if bundle.metadata:
        lines.append("Metadata:")
        for key, value in sorted(bundle.metadata.items()):
            lines.append(f"- {key}: {value}")
    return "\n".join(lines)


def graph_to_dict(graph: BackboneGraph) -> Dict[str, object]:
    """Return a deterministic dict representation of a graph."""
    def _normalized_order(order: Optional[Dict[str, object]]) -> Optional[Dict[str, object]]:
        if order is None:
            return None
        position = order.get("position")
        key = order.get("key")
        cleaned: Dict[str, object] = {}
        if position is not None:
            cleaned["position"] = position
        if key is not None:
            cleaned["key"] = key
        return cleaned if cleaned else None

    nodes = []
    for _, node in deterministic_nodes(graph):
        meta = {
            "tags": list(node.meta.tags),
            "created": node.meta.created,
            "modified": node.meta.modified,
            "order": _normalized_order(node.meta.order),
        }
        # Include newer metadata only when present to avoid noisy None fields.
        if node.meta.role is not None:
            meta["role"] = node.meta.role
        if node.meta.state is not None:
            meta["state"] = node.meta.state
        if node.meta.thread is not None:
            meta["thread"] = node.meta.thread
        if node.meta.projection_hints:
            meta["projection_hints"] = node.meta.projection_hints
        if node.meta.lineage:
            meta["lineage"] = node.meta.lineage

        nodes.append(
            {
                "type": node.type,
                "id": node.id,
                **({"name": node.name} if node.name is not None else {}),
                "semantic": asdict(node.semantic),
                "body": {"format": node.body.format, "content": node.body.content},
                "meta": meta,
            }
        )

    edges: List[Dict[str, object]] = []
    for _, edge in deterministic_edges(graph):
        edge_map: Dict[str, object] = {
            "id": edge.id,
            "type": edge.type,
            "from_id": edge.from_id,
            "to_id": edge.to_id,
        }
        if edge.role is not None:
            edge_map["role"] = edge.role
        if edge.projection:
            edge_map["projection"] = edge.projection
        edges.append(edge_map)
    annotations = {
        target: [_annotation_to_mapping(item) for item in items]
        for target, items in sorted(_collect_annotations_by_target(graph).items())
    }
    result: Dict[str, object] = {"nodes": nodes, "edges": edges}
    if annotations:
        result["annotations"] = annotations
    return result


def events_to_list(events: Iterable[EventLogEntry]) -> List[Dict[str, object]]:
    """Return deterministic list of event dictionaries."""
    return [event.to_dict() for event in deterministic_events(events)]


def bundle_to_dict(bundle: Bundle) -> Dict[str, object]:
    """Return a deterministic dict representation of a bundle."""
    return {
        "id": bundle.id,
        "name": bundle.name,
        "nodes": sorted(bundle.nodes),
        "edges": sorted(bundle.edges),
        "events": sorted(bundle.events),
        "metadata": dict(sorted(bundle.metadata.items())),
    }


def bundle_to_dict_with_snapshot_identity(bundle: Bundle, graph: Optional[BackboneGraph]) -> Dict[str, object]:
    """Return bundle dict and, if a graph is provided, attach snapshot identity."""

    payload = bundle_to_dict(bundle)
    if graph is None:
        return payload
    snapshot_payload = snapshot_dict(graph)
    payload["snapshot_identity"] = snapshot_identity(snapshot_payload, canonical_version=CANONICAL_VERSION)
    return payload


def graph_to_json(graph: BackboneGraph) -> str:
    return json.dumps(graph_to_dict(graph), sort_keys=True, ensure_ascii=False)


def events_to_json(events: Iterable[EventLogEntry]) -> str:
    return json.dumps(events_to_list(events), sort_keys=True, ensure_ascii=False)


def bundle_to_json(bundle: Bundle) -> str:
    return json.dumps(bundle_to_dict(bundle), sort_keys=True, ensure_ascii=False)


def bundle_to_json_with_snapshot_identity(bundle: Bundle, graph: Optional[BackboneGraph]) -> str:
    """Serialize bundle to JSON with optional snapshot identity block."""

    return json.dumps(bundle_to_dict_with_snapshot_identity(bundle, graph), sort_keys=True, ensure_ascii=False)


def subgraph_for_ids(graph: BackboneGraph, node_ids: Sequence[str], edge_ids: Sequence[str]) -> BackboneGraph:
    """Create a BackboneGraph containing only the specified nodes/edges."""
    subset = BackboneGraph()
    for node_id in node_ids:
        if node_id in graph.nodes:
            subset.nodes[node_id] = graph.nodes[node_id]
    for edge_id in edge_ids:
        edge = graph.edges.get(edge_id)
        if edge and edge.from_id in subset.nodes and edge.to_id in subset.nodes:
            subset.edges[edge_id] = edge
    return subset


@dataclass(frozen=True)
class DotNodeStyle:
    """Defines the DOT styling attributes for a node."""

    shape: str
    style: str
    color: str
    fillcolor: Optional[str] = None

    def format_attributes(self, label: str) -> str:
        parts = [
            f'label="{label}"',
            f'shape="{self.shape}"',
            f'style="{self.style}"',
            f'color="{self.color}"',
        ]
        if self.fillcolor:
            parts.append(f'fillcolor="{self.fillcolor}"')
        return " ".join(parts)


NODE_STYLE_MAP: Dict[str, DotNodeStyle] = {
    "definition": DotNodeStyle(shape="ellipse", style="filled", color="dodgerblue4", fillcolor="aliceblue"),
    "instance": DotNodeStyle(shape="ellipse", style="filled", color="seagreen4", fillcolor="honeydew2"),
    "annotation": DotNodeStyle(shape="note", style="filled,dashed", color="gray40", fillcolor="gray95"),
    "cell": DotNodeStyle(shape="box", style="rounded,filled", color="saddlebrown", fillcolor="lemonchiffon"),
}
DEFAULT_NODE_STYLE = DotNodeStyle(shape="ellipse", style="filled", color="black", fillcolor="white")
LEGEND_ENTRIES: List[Tuple[str, str]] = [
    ("definition", "Definition node"),
    ("instance", "Instance node"),
    ("annotation", "Annotation node"),
    ("cell", "Cell node"),
]


def _dot_style_for_node(node: Node) -> DotNodeStyle:
    if node.body.format == "cell":
        return NODE_STYLE_MAP["cell"]
    return NODE_STYLE_MAP.get(node.type, DEFAULT_NODE_STYLE)


def _dot_label_for_node(node_id: str, node: Node) -> str:
    if node.body.format == "cell" and isinstance(node.body.content, dict):
        cell = node.body.content.get("cell")
        if isinstance(cell, dict):
            cell_type = cell.get("cell_type") or "cell"
            language = cell.get("language")
            label_parts = [node_id, f"({cell_type})"]
            if isinstance(language, str) and language:
                label_parts.append(f"[{language}]")
            return "\\n".join(label_parts)

    if node.type == "annotation":
        base = node.name or node_id
        label_parts = [base, "(annotation)"]
        role_hint = getattr(node.meta, "role", None)
        if isinstance(role_hint, str) and role_hint:
            label_parts.append(f"[{role_hint}]")
        return "\\n".join(label_parts)

    name = node.name or node_id
    return "\\n".join([name, f"({node.type})"])


def _dot_legend_cluster() -> List[str]:
    lines: List[str] = ['  subgraph cluster_legend {', '    label="Legend"; style="dashed";']
    for key, label in LEGEND_ENTRIES:
        styled_label = NODE_STYLE_MAP.get(key, DEFAULT_NODE_STYLE)
        attrs = styled_label.format_attributes(label)
        lines.append(f'    "_rhizome_legend_{key}" [{attrs}];')
    lines.append("  }")
    return lines


def _dot_attrs_for_node(node_id: str, node: Node) -> str:
    """Return DOT attributes for a node, styled by metadata."""

    style = _dot_style_for_node(node)
    label = _dot_label_for_node(node_id, node)
    return style.format_attributes(label)


def _format_cell_details(node: Node, show_outputs: bool) -> List[str]:
    """Render indented cell details for text view when present."""

    if node.body.format != "cell":
        return []
    content = node.body.content
    if not isinstance(content, dict):
        return []
    cell = content.get("cell")
    if not isinstance(cell, dict):
        return []

    lines: List[str] = []
    language = cell.get("language")
    if isinstance(language, str) and language:
        lines.append(f"  language={language}")
    source = cell.get("source")
    if isinstance(source, str) and source:
        first_line = source.splitlines()[0]
        lines.append(f"  source: {first_line}")
    outputs = cell.get("outputs")
    if isinstance(outputs, list):
        lines.append(f"  outputs={len(outputs)}")
        if show_outputs and outputs:
            for idx, output in enumerate(outputs):
                lines.append(f"    output[{idx}]: {output.get('type')}")
    return lines
