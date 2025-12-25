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
from .nodes import BodySection, MetaSection, Node, NodeValidationError, SemanticSection, load_node
from rhizome.projection.identity import anchor_uuid, tag_for_origin
from rhizome.projection.metadata import validate_projection_metadata
from rhizome.tools.chunker import Chunk, ChunkReason, validate_chunks


@dataclass
class GraphEdge:
    """In-memory representation of a single edge in the graph."""

    id: str
    type: str
    from_id: str
    to_id: str
    role: Optional[str] = None
    projection: Optional[Dict[str, object]] = None
    meta: Optional[Dict[str, object]] = None


@dataclass
class ConversationProjectionState:
    """Tracks conversation projection ordering for a source."""

    projection_type: str
    last_order: Optional[int] = None
    last_node_id: Optional[str] = None


@dataclass
class BackboneGraph:
    """Minimal Backbone Graph state derived from events."""

    nodes: Dict[str, Node] = field(default_factory=dict)
    edges: Dict[str, GraphEdge] = field(default_factory=dict)
    conversation_state: Dict[str, ConversationProjectionState] = field(default_factory=dict)
    projection_identities: Dict[Tuple[str, str, str], str] = field(default_factory=dict)
    node_event_ids: Dict[str, str] = field(default_factory=dict)
    edge_event_ids: Dict[str, str] = field(default_factory=dict)
    event_locations: Dict[str, Tuple[Optional[str], Optional[int]]] = field(default_factory=dict)
    chunks_by_doc: Dict[Tuple[str, str], List[Chunk]] = field(default_factory=dict)
    chunk_event_ids: Dict[str, str] = field(default_factory=dict)
    diagnostics: List[Dict[str, object]] = field(default_factory=list)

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
            event_id = self.node_event_ids.pop(node_id, None)
            if event_id:
                self.event_locations.pop(event_id, None)
        # Drop edges incident to this node to keep the graph consistent.
        to_delete = [eid for eid, e in self.edges.items() if e.from_id == node_id or e.to_id == node_id]
        for eid in to_delete:
            del self.edges[eid]
            edge_event_id = self.edge_event_ids.pop(eid, None)
            if edge_event_id:
                self.event_locations.pop(edge_event_id, None)

    def add_edge(self, edge: GraphEdge) -> None:
        if edge.id in self.edges:
            raise ValueError(f"edge already exists: {edge.id}")
        if edge.from_id not in self.nodes or edge.to_id not in self.nodes:
            raise ValueError("edges must connect existing nodes")
        if edge.type == "semantic":
            _ensure_no_semantic_cycle(self, edge.from_id, edge.to_id)
        _register_projection_identity_from_mapping(self, edge.projection or {})
        self.edges[edge.id] = edge

    def delete_edge(self, edge_id: str) -> None:
        if edge_id in self.edges:
            del self.edges[edge_id]
            edge_event_id = self.edge_event_ids.pop(edge_id, None)
            if edge_event_id:
                self.event_locations.pop(edge_event_id, None)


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
    node_obj = payload.get("node") or payload.get("annotation")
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
        _register_projection_identity_from_node(graph, node)
        graph.add_node(node)
        graph.node_event_ids[node.id] = event.id
        graph.event_locations[event.id] = (
            str(event.source_path) if event.source_path else None,
            event.line_number,
        )
    elif etype == "node_updated":
        prior_id = payload.get("prior_id")
        if not isinstance(prior_id, str):
            raise ValueError("node_updated payload must include prior_id string")
        node = _load_node_from_payload(payload)
        if node.id != prior_id:
            raise ValueError("node_updated payload id must match prior_id")
        _register_projection_identity_from_node(graph, node)
        graph.update_node(node)
        graph.node_event_ids[node.id] = event.id
        graph.event_locations[event.id] = (
            str(event.source_path) if event.source_path else None,
            event.line_number,
        )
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
        projection = edge_obj.get("projection") if isinstance(edge_obj.get("projection"), dict) else None
        if not isinstance(edge_id, str):
            raise ValueError("edge.id must be a string")
        if not isinstance(edge_type, str):
            raise ValueError("edge.type must be a string")
        if not isinstance(from_id, str) or not isinstance(to_id, str):
            raise ValueError("edge.from and edge.to must be strings")
        if projection:
            validation = validate_projection_metadata(projection, canonical_origin_key="source")
            if validation.errors:
                details = "; ".join(f"{err.path}: {err.message}" for err in validation.errors)
                raise ValueError(f"edge projection metadata invalid: {details}")
            projection = validation.value
        meta = edge_obj.get("meta")
        graph.add_edge(
            GraphEdge(
                id=edge_id,
                type=edge_type,
                from_id=from_id,
                to_id=to_id,
                role=role if isinstance(role, str) else None,
                projection=projection,
                meta=meta if isinstance(meta, dict) else None,
            )
        )
        graph.edge_event_ids[edge_id] = event.id
        graph.event_locations[event.id] = (
            str(event.source_path) if event.source_path else None,
            event.line_number,
        )
    elif etype == "edge_deleted":
        edge_id = payload.get("id")
        if not isinstance(edge_id, str):
            raise ValueError("edge_deleted payload must include id string")
        graph.delete_edge(edge_id)
    elif etype == "append_message":
        _apply_append_message_event(graph, event)
    elif etype in {"prompt_captured", "response_captured"}:
        return
    elif etype in {"cell_created", "cell_updated", "cell_deleted", "cell_executed"}:
        _apply_cell_event(graph, event)
    elif etype == "annotation_created":
        node = _load_node_from_payload(payload)
        if node.type != "annotation":
            raise ValueError("annotation_created payload must be an annotation node")
        _register_projection_identity_from_node(graph, node)
        graph.add_node(node)
        graph.node_event_ids[node.id] = event.id
        graph.event_locations[event.id] = (
            str(event.source_path) if event.source_path else None,
            event.line_number,
        )
    elif etype == "annotation_updated":
        prior_id = payload.get("prior_id")
        if not isinstance(prior_id, str):
            raise ValueError("annotation_updated payload must include prior_id string")
        node = _load_node_from_payload(payload)
        if node.type != "annotation":
            raise ValueError("annotation_updated payload must be an annotation node")
        if node.id != prior_id:
            raise ValueError("annotation_updated payload id must match prior_id")
        _register_projection_identity_from_node(graph, node)
        graph.update_node(node)
        graph.node_event_ids[node.id] = event.id
    elif etype == "annotation_deleted":
        node_id = payload.get("id")
        if not isinstance(node_id, str):
            raise ValueError("annotation_deleted payload must include id string")
        graph.delete_node(node_id)
    elif etype == "annotation_reordered":
        node_id = payload.get("id")
        order_obj = payload.get("order")
        if not isinstance(node_id, str):
            raise ValueError("annotation_reordered payload must include id string")
        if order_obj is not None and not isinstance(order_obj, dict):
            raise ValueError("annotation_reordered payload order must be a mapping if provided")
        node = graph.nodes.get(node_id)
        if node is None:
            raise ValueError(f"cannot reorder missing annotation: {node_id}")
        if node.type != "annotation":
            raise ValueError("annotation_reordered target must be an annotation node")
        position = order_obj.get("position") if isinstance(order_obj, dict) else None
        key = order_obj.get("key") if isinstance(order_obj, dict) else None
        new_order = {}
        if isinstance(position, int):
            new_order["position"] = position
        if isinstance(key, str):
            new_order["key"] = key
        updated_meta = node.meta
        updated_meta.order = new_order if new_order else None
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
        graph.node_event_ids[node.id] = event.id
        graph.event_locations[event.id] = (
            str(event.source_path) if event.source_path else None,
            event.line_number,
        )
    elif etype in {"meta_attached", "meta_detached"}:
        from rhizome.reducer.annotations import apply_meta_event
        apply_meta_event(graph, event)
    elif etype == "diagnostic_created":
        graph.diagnostics.append(payload)
        graph.event_locations[event.id] = (
            str(event.source_path) if event.source_path else None,
            event.line_number,
        )
    elif etype in {"chunk_created", "chunk_replaced"}:
        _apply_chunk_event(graph, event)
    else:
        raise ValueError(f"unsupported event type for reducer: {etype}")


def _apply_cell_event(graph: BackboneGraph, event: EventLogEntry) -> None:
    """Project cell_* events into annotation nodes with execution history."""

    payload: Dict[str, object] = event.payload  # type: ignore[assignment]
    etype = event.type

    if etype == "cell_deleted":
        node_id = payload.get("id")
        if not isinstance(node_id, str):
            raise ValueError("cell_deleted payload must include id string")
        graph.delete_node(node_id)
        return

    prior: Optional[Node] = None
    if isinstance(payload.get("cell"), dict):
        cell_id = payload["cell"].get("id")  # type: ignore[index]
        if isinstance(cell_id, str):
            prior = graph.nodes.get(cell_id)

    node = _cell_payload_to_node(payload, event.ts, event.type, prior)

    if etype == "cell_created":
        graph.add_node(node)
        graph.node_event_ids[node.id] = event.id
        graph.event_locations[event.id] = (
            str(event.source_path) if event.source_path else None,
            event.line_number,
        )
    elif etype in {"cell_updated", "cell_executed"}:
        if node.id not in graph.nodes:
            raise ValueError(f"cannot {etype} missing cell: {node.id}")
        graph.update_node(node)
        graph.node_event_ids[node.id] = event.id
        graph.event_locations[event.id] = (
            str(event.source_path) if event.source_path else None,
            event.line_number,
        )
    else:
        raise ValueError(f"unsupported cell event type: {etype}")


def _parse_chunk(chunk_obj: Dict[str, object]) -> Chunk:
    chunk_id = chunk_obj.get("chunk_id")
    start = chunk_obj.get("start")
    end = chunk_obj.get("end")
    text = chunk_obj.get("text")
    role = chunk_obj.get("semantic_role")
    reasons_raw = chunk_obj.get("reasons")
    if not isinstance(chunk_id, str):
        raise ValueError("chunk.chunk_id must be a string")
    if not isinstance(start, int) or not isinstance(end, int):
        raise ValueError("chunk start/end must be ints")
    if not isinstance(text, str):
        raise ValueError("chunk text must be a string")
    role_dict = role if isinstance(role, dict) else None
    reasons: List[ChunkReason] = []
    if isinstance(reasons_raw, list):
        for entry in reasons_raw:
            if not isinstance(entry, dict):
                continue
            rng = entry.get("range") if isinstance(entry.get("range"), dict) else {}
            start_val = rng.get("start") if isinstance(rng.get("start"), int) else start
            end_val = rng.get("end") if isinstance(rng.get("end"), int) else end
            reasons.append(
                ChunkReason(
                    reason_kind=str(entry.get("reason_kind")),
                    source=str(entry.get("source")),
                    rule_id=entry.get("rule_id"),
                    label=entry.get("label"),
                    start=start_val,
                    end=end_val,
                    message=entry.get("message"),
                    provenance=entry.get("provenance") if isinstance(entry.get("provenance"), dict) else None,
                    confidence=entry.get("confidence"),
                )
            )
    return Chunk(chunk_id=chunk_id, start=start, end=end, text=text, semantic_role=role_dict, reasons=reasons)


def _apply_chunk_event(graph: BackboneGraph, event: EventLogEntry) -> None:
    payload: Dict[str, object] = event.payload  # type: ignore[assignment]
    doc_identity = payload.get("doc_identity")
    projection_origin = payload.get("projection_origin")
    if not isinstance(doc_identity, str) or not isinstance(projection_origin, str):
        raise ValueError("chunk event payload must include doc_identity and projection_origin strings")
    chunk_obj = payload.get("chunk")
    if not isinstance(chunk_obj, dict):
        raise ValueError("chunk event payload must include chunk mapping")
    chunk = _parse_chunk(chunk_obj)
    doc_key = (doc_identity, projection_origin)
    prior_chunks = graph.chunks_by_doc.get(doc_key, [])
    # Enforce overlap/id invariants within the projection (assumes input sorted by start)
    validate_chunks(prior_chunks + [chunk])
    # Lineage: prevent reuse of chunk_id with divergent spans/roles
    if chunk.chunk_id in graph.chunk_event_ids:
        existing_event = graph.chunk_event_ids[chunk.chunk_id]
        raise ValueError(f"chunk_id already seen in log (event {existing_event}): {chunk.chunk_id}")
    graph.chunks_by_doc.setdefault(doc_key, []).append(chunk)
    graph.chunk_event_ids[chunk.chunk_id] = event.id
    graph.event_locations[event.id] = (
        str(event.source_path) if event.source_path else None,
        event.line_number,
    )


def _cell_payload_to_node(payload: Dict[str, object], ts: str, event_type: str, prior: Optional[Node]) -> Node:
    cell_obj = payload.get("cell")
    if not isinstance(cell_obj, dict):
        raise ValueError("cell_* payload must include cell mapping")

    node_id = cell_obj.get("id")
    notebook_id = cell_obj.get("notebook_id")
    cell_id = cell_obj.get("cell_id")
    cell_type = cell_obj.get("cell_type") or "code"
    language = cell_obj.get("language") or ""
    source = cell_obj.get("source")
    metadata = cell_obj.get("metadata") if isinstance(cell_obj.get("metadata"), dict) else {}
    outputs_raw = cell_obj.get("outputs") if isinstance(cell_obj.get("outputs"), list) else None

    if not isinstance(node_id, str):
        raise ValueError("cell.id must be a string")
    if not isinstance(notebook_id, str):
        raise ValueError("cell.notebook_id must be a string")
    if not isinstance(cell_id, str):
        raise ValueError("cell.cell_id must be a string")
    if source is None or not isinstance(source, str):
        raise ValueError("cell.source must be a string")

    # Preserve prior execution history and outputs if updating/executing without explicit outputs.
    execution_history: List[Dict[str, object]] = []
    prior_outputs: Optional[List[Dict[str, object]]] = None
    if prior and prior.body.format == "cell" and isinstance(prior.body.content, dict):
        prior_content = prior.body.content
        exec_raw = prior_content.get("execution")
        if isinstance(exec_raw, list):
            execution_history = [entry for entry in exec_raw if isinstance(entry, dict)]
        prior_cell = prior_content.get("cell")
        if isinstance(prior_cell, dict) and isinstance(prior_cell.get("outputs"), list):
            prior_outputs = [entry for entry in prior_cell["outputs"] if isinstance(entry, dict)]

    cleaned_outputs = [item for item in outputs_raw or [] if isinstance(item, dict)]
    if event_type == "cell_executed":
        execution_history = execution_history or []
        if cleaned_outputs:
            execution_history.append({"ts": ts, "outputs": cleaned_outputs})
    elif outputs_raw is None and prior_outputs is not None:
        cleaned_outputs = prior_outputs

    cell_content: Dict[str, object] = {
        "id": node_id,
        "notebook_id": notebook_id,
        "cell_id": cell_id,
        "cell_type": cell_type,
        "language": language,
        "source": source,
        "metadata": metadata,
    }
    if cleaned_outputs:
        cell_content["outputs"] = cleaned_outputs

    content: Dict[str, object] = {"cell": cell_content}
    if execution_history:
        content["execution"] = execution_history

    tags: List[str] = ["notebook_cell", f"notebook:{notebook_id}", f"cell_type:{cell_type}"]
    extra_tags = metadata.get("tags", [])
    if isinstance(extra_tags, list):
        tags.extend(str(tag) for tag in extra_tags if isinstance(tag, str))
    order_raw = metadata.get("order")
    order_meta = None
    if order_raw is not None:
        if not isinstance(order_raw, dict):
            raise ValueError("cell.metadata.order must be a mapping with position/key")
        position = order_raw.get("position")
        key = order_raw.get("key")
        cleaned = {}
        if isinstance(position, int):
            cleaned["position"] = position
        if isinstance(key, str):
            cleaned["key"] = key
        order_meta = cleaned if cleaned else None

    meta = MetaSection(
        tags=tags,
        order=order_meta,
    )

    return Node(
        type="annotation",
        id=node_id,
        name=None,
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="cell", content=content),
        meta=meta,
    )


def _apply_append_message_event(graph: BackboneGraph, event: EventLogEntry) -> None:
    payload: Dict[str, object] = event.payload  # type: ignore[assignment]

    role = payload.get("role")
    if not isinstance(role, str):
        raise ValueError("append_message payload must include role string")
    content = payload.get("content")
    if not isinstance(content, str):
        raise ValueError("append_message payload must include content string")

    metadata = event.metadata
    if not isinstance(metadata, dict):
        raise ValueError("append_message event must include metadata")
    projection_raw = metadata.get("projection")
    if not isinstance(projection_raw, dict):
        raise ValueError("append_message metadata must include projection mapping")

    validation = validate_projection_metadata(
        projection_raw,
        canonical_origin_key="projection_source",
    )
    if validation.errors:
        details = "; ".join(f"{err.path}: {err.message}" for err in validation.errors)
        raise ValueError(f"append_message projection metadata invalid: {details}")

    projection_source = validation.value.get("projection_source")
    if not isinstance(projection_source, str):
        raise ValueError("projection_source must be a string")

    projection_type = projection_raw.get("projection_type")
    if not isinstance(projection_type, str):
        raise ValueError("projection_type must be a string")

    projection_id = projection_raw.get("projection_id")
    if not isinstance(projection_id, str):
        raise ValueError("projection_id must be a string")

    projection_order = projection_raw.get("projection_order")
    if not isinstance(projection_order, int):
        raise ValueError("projection_order must be an integer")

    _register_projection_identity_from_mapping(graph, projection_raw)

    state = graph.conversation_state.get(projection_source)
    if state is None:
        state = ConversationProjectionState(projection_type=projection_type)
        graph.conversation_state[projection_source] = state
    elif state.projection_type != projection_type:
        raise ValueError(
            "projection_type mutated for source "
            f"{projection_source}: {state.projection_type} -> {projection_type}"
        )

    if state.last_order is not None and projection_order != state.last_order + 1:
        raise ValueError(
            f"non-sequential projection_order {projection_order} for source {projection_source}"
        )

    node = Node(
        type="annotation",
        id=projection_id,
        name=None,
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="text", content=content),
        meta=MetaSection(
            tags=[tag_for_origin("conversation"), f"role:{role}"],
            created=event.ts,
            modified=None,
            role=role,
            state=None,
            thread=None,
            projection_hints=None,
            order={"position": projection_order},
            lineage=None,
        ),
    )
    graph.add_node(node)
    graph.node_event_ids[node.id] = event.id
    graph.event_locations[event.id] = (
        str(event.source_path) if event.source_path else None,
        event.line_number,
    )

    prev_order = state.last_order
    prev_node = state.last_node_id
    if prev_order is not None and prev_node is not None:
        edge_id = anchor_uuid("conversation", projection_source, f"{prev_order}->{projection_order}")
        graph.add_edge(
            GraphEdge(
                id=edge_id,
                type="semantic",
                from_id=prev_node,
                to_id=projection_id,
                role=None,
                projection={"projection_type": projection_type, "projection_source": projection_source},
            )
        )

    state.last_order = projection_order
    state.last_node_id = projection_id


def reduce_events(graph: BackboneGraph, events: Iterable[EventLogEntry]) -> BackboneGraph:
    """Apply a sequence of events to a graph and return it."""

    for event in events:
        apply_event(graph, event)
    return graph


def _normalize_projection_identity(raw: Dict[str, object]) -> Optional[Tuple[str, str, str, str]]:
    """Extract a canonical projection identity tuple from metadata-like payloads."""

    origin = raw.get("projection_type") or raw.get("origin") or raw.get("source")
    path = raw.get("projection_source") or raw.get("path") or raw.get("source")
    anchor = raw.get("anchor")
    if anchor is None and "projection_order" in raw:
        anchor = raw.get("projection_order")
    uuid_val = raw.get("uuid") or raw.get("projection_id")

    if isinstance(anchor, int):
        anchor = str(anchor)

    if (
        isinstance(origin, str)
        and origin
        and isinstance(path, str)
        and path
        and anchor is not None
        and isinstance(str(anchor), str)
        and anchor != ""
        and isinstance(uuid_val, str)
        and uuid_val
    ):
        return origin, path, str(anchor), uuid_val
    return None


def _register_projection_identity_from_mapping(graph: BackboneGraph, raw: Dict[str, object]) -> None:
    identity = _normalize_projection_identity(raw)
    if identity:
        origin, path, anchor, uuid_val = identity
        existing = graph.projection_identities.get((origin, path, anchor))
        if existing and existing != uuid_val:
            raise ValueError(
                f"projection identity conflict for origin={origin} path={path} anchor={anchor}: "
                f"{existing} != {uuid_val}"
            )
        graph.projection_identities[(origin, path, anchor)] = uuid_val


def _register_projection_identity_from_node(graph: BackboneGraph, node: Node) -> None:
    hints = node.meta.projection_hints or {}
    _register_projection_identity_from_mapping(graph, hints)
# Deterministic ordering helpers (single choke point for viewer/tests)


def deterministic_nodes(graph: BackboneGraph) -> List[Tuple[str, Node]]:
    return sorted(graph.nodes.items())


def deterministic_edges(graph: BackboneGraph) -> List[Tuple[str, GraphEdge]]:
    return sorted(graph.edges.items())
