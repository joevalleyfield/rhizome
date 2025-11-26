"""In-memory Backbone Graph and event reducer.

This module provides a minimal graph representation plus a reducer that
applies Schema v0 events (see ``schema/event.md``) to derive state from the
event log. It intentionally focuses on core semantics:

- nodes keyed by id
- edges keyed by id and grouped by type
- semantic DAG validation on new semantic edges
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Tuple

from .event_log import EventLogEntry
from .nodes import Node, NodeValidationError, load_node


@dataclass
class GraphEdge:
    """In-memory representation of a single edge in the graph."""

    id: str
    type: str
    from_id: str
    to_id: str
    role: Optional[str] = None


@dataclass
class BackboneGraph:
    """Minimal Backbone Graph state derived from events."""

    nodes: Dict[str, Node] = field(default_factory=dict)
    edges: Dict[str, GraphEdge] = field(default_factory=dict)

    def add_node(self, node: Node) -> None:
        if node.id in self.nodes:
            raise ValueError(f"node already exists: {node.id}")
        self.nodes[node.id] = node

    def update_node(self, node: Node) -> None:
        if node.id not in self.nodes:
            raise ValueError(f"cannot update missing node: {node.id}")
        self.nodes[node.id] = node

    def delete_node(self, node_id: str) -> None:
        if node_id in self.nodes:
            del self.nodes[node_id]
        # Drop edges incident to this node to keep the graph consistent.
        to_delete = [eid for eid, e in self.edges.items() if e.from_id == node_id or e.to_id == node_id]
        for eid in to_delete:
            del self.edges[eid]

    def add_edge(self, edge: GraphEdge) -> None:
        if edge.id in self.edges:
            raise ValueError(f"edge already exists: {edge.id}")
        if edge.from_id not in self.nodes or edge.to_id not in self.nodes:
            raise ValueError("edges must connect existing nodes")
        if edge.type == "semantic":
            _ensure_no_semantic_cycle(self, edge.from_id, edge.to_id)
        self.edges[edge.id] = edge

    def delete_edge(self, edge_id: str) -> None:
        if edge_id in self.edges:
            del self.edges[edge_id]


def _ensure_no_semantic_cycle(graph: BackboneGraph, source: str, target: str) -> None:
    """Raise if adding an edge source -> target would create a semantic cycle."""

    # Check reachability from target back to source via existing semantic edges.
    stack: List[str] = [target]
    visited: set[str] = set()
    while stack:
        current = stack.pop()
        if current == source:
            raise ValueError("semantic DAG constraint violated (cycle detected)")
        if current in visited:
            continue
        visited.add(current)
        for edge in graph.edges.values():
            if edge.type != "semantic":
                continue
            if edge.from_id == current and edge.to_id not in visited:
                stack.append(edge.to_id)


def _load_node_from_payload(payload: Dict[str, object]) -> Node:
    node_obj = payload.get("node")
    if not isinstance(node_obj, dict):
        raise NodeValidationError("node payload must be a mapping")
    # Serialize to YAML and back through ``load_node`` to keep a single path
    # for validation and representation.
    import io
    import yaml

    buffer = io.StringIO()
    yaml.safe_dump(node_obj, buffer)
    text = buffer.getvalue()

    # Use a pseudo-path load by feeding the YAML string to ``safe_load``
    # and then applying the same structural checks as regular files.
    loaded = yaml.safe_load(text)
    if not isinstance(loaded, dict):
        raise NodeValidationError("loaded node must be a mapping")
    # ``load_node`` expects a Path, so we mirror its parsing logic here for
    # now. In a future refactor we may split parsing from IO.
    from .nodes import _expect_mapping as _expect_mapping_nodes  # type: ignore[attr-defined]
    from .nodes import _parse_body as _parse_body_nodes  # type: ignore[attr-defined]
    from .nodes import _parse_meta as _parse_meta_nodes  # type: ignore[attr-defined]
    from .nodes import _parse_semantic as _parse_semantic_nodes  # type: ignore[attr-defined]

    mapping = _expect_mapping_nodes(loaded, "node")
    node_type = mapping.get("type")
    node_id = mapping.get("id")
    name = mapping.get("name")
    if not isinstance(node_type, str):
        raise NodeValidationError("node.type must be a string")
    if not isinstance(node_id, str):
        raise NodeValidationError("node.id must be a string")
    if "semantic" not in mapping or "body" not in mapping or "meta" not in mapping:
        raise NodeValidationError("node payload missing required sections")
    semantic = _parse_semantic_nodes(mapping["semantic"])
    body = _parse_body_nodes(mapping["body"])
    meta = _parse_meta_nodes(mapping["meta"])
    return Node(type=node_type, id=node_id, name=name, semantic=semantic, body=body, meta=meta)


def apply_event(graph: BackboneGraph, event: EventLogEntry) -> None:
    """Apply a single Schema v0 event to the graph.

    Event shapes must follow ``schema/event.md``. This function is deliberately
    strict: unexpected structures raise ``ValueError`` or
    ``NodeValidationError``.
    """

    etype = event.type
    payload: Dict[str, object] = event.payload  # type: ignore[assignment]

    if etype == "node_created":
        node = _load_node_from_payload(payload)
        graph.add_node(node)
    elif etype == "node_updated":
        prior_id = payload.get("prior_id")
        if not isinstance(prior_id, str):
            raise ValueError("node_updated payload must include prior_id string")
        node = _load_node_from_payload(payload)
        if node.id != prior_id:
            raise ValueError("node_updated payload id must match prior_id")
        graph.update_node(node)
    elif etype == "node_deleted":
        node_id = payload.get("id")
        if not isinstance(node_id, str):
            raise ValueError("node_deleted payload must include id string")
        graph.delete_node(node_id)
    elif etype == "edge_created":
        edge_obj = payload.get("edge")
        if not isinstance(edge_obj, dict):
            raise ValueError("edge_created payload must include edge mapping")
        edge_id = edge_obj.get("id")
        edge_type = edge_obj.get("type")
        from_id = edge_obj.get("from")
        to_id = edge_obj.get("to")
        role = edge_obj.get("role")
        if not isinstance(edge_id, str):
            raise ValueError("edge.id must be a string")
        if not isinstance(edge_type, str):
            raise ValueError("edge.type must be a string")
        if not isinstance(from_id, str) or not isinstance(to_id, str):
            raise ValueError("edge.from and edge.to must be strings")
        graph.add_edge(
            GraphEdge(
                id=edge_id,
                type=edge_type,
                from_id=from_id,
                to_id=to_id,
                role=role if isinstance(role, str) else None,
            )
        )
    elif etype == "edge_deleted":
        edge_id = payload.get("id")
        if not isinstance(edge_id, str):
            raise ValueError("edge_deleted payload must include id string")
        graph.delete_edge(edge_id)
    elif etype in {"meta_attached", "meta_detached"}:
        # For Schema v0 we treat meta events as no-ops at the core graph
        # level. Higher layers may interpret them and project into views.
        return
    else:
        raise ValueError(f"unsupported event type for reducer: {etype}")


def reduce_events(graph: BackboneGraph, events: Iterable[EventLogEntry]) -> BackboneGraph:
    """Apply a sequence of events to a graph and return it."""

    for event in events:
        apply_event(graph, event)
    return graph


# Deterministic ordering helpers (single choke point for viewer/tests)


def deterministic_nodes(graph: BackboneGraph) -> List[Tuple[str, Node]]:
    return sorted(graph.nodes.items())


def deterministic_edges(graph: BackboneGraph) -> List[Tuple[str, GraphEdge]]:
    return sorted(graph.edges.items())
