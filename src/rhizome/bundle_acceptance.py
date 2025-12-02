"""Bundle acceptance validator and event planner.

This module turns bundle proposals (e.g. from ``rhizome.markdown``) into a
deterministic set of events or a structured list of validation errors. The
contract mirrors ``schema/bundle-acceptance.md``: validation is pure,
acceptance is atomic, and canonical state is never mutated to "heal" a
proposal.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Dict, Iterable, List, Literal, Optional, Tuple

from rhizome.bundles import Bundle
from rhizome.event_log import EventDict
from rhizome.graph import BackboneGraph
from rhizome.ids import random_uuid
from rhizome.nodes import Node, NodeValidationError, node_from_dict
from rhizome.projection.resolve import index_by_projection_uuid, resolve_node_any
from rhizome.provenance import PROVENANCE_EDGE_ROLES, ProvenanceEdgeInput, build_provenance_edge_mapping


MessageLevel = Literal["ERROR", "SUGGEST", "CHOICE"]
MessageBucket = Literal["canonical_conflict", "internal_inconsistent", "ambiguous"]


@dataclass
class ValidationMessage:
    """Actionable validation feedback for a bundle proposal."""

    level: MessageLevel
    bucket: MessageBucket
    text: str


@dataclass
class ProposedEdge:
    """Normalized edge representation used during validation/emission."""

    id: str
    type: str
    from_id: str
    to_id: str
    role: Optional[str] = None
    projection: Optional[Dict[str, object]] = None
    meta: Optional[Dict[str, object]] = None


@dataclass
class ProposalView:
    """Parsed view of a proposal usable by validator and emitter."""

    bundle: Bundle
    nodes: Dict[str, Node]
    edges: Dict[str, ProposedEdge]


@dataclass
class BundleAcceptanceResult:
    """Combined validation + emission outcome."""

    proposal: ProposalView
    messages: List[ValidationMessage]
    events: List[EventDict]

    @property
    def valid(self) -> bool:
        return not any(m.level == "ERROR" for m in self.messages)


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _edge_from_dict(mapping: Dict[str, object]) -> ProposedEdge:
    edge_id = mapping.get("id")
    edge_type = mapping.get("type")
    from_id = mapping.get("from")
    to_id = mapping.get("to")
    role = mapping.get("role")
    if not isinstance(edge_id, str) or not edge_id:
        raise ValueError("edge.id must be a non-empty string")
    if not isinstance(edge_type, str) or not edge_type:
        raise ValueError("edge.type must be a non-empty string")
    if not isinstance(from_id, str) or not isinstance(to_id, str):
        raise ValueError("edge.from and edge.to must be strings")
    if role is not None and not isinstance(role, str):
        raise ValueError("edge.role must be a string if provided")
    projection = mapping.get("projection") if isinstance(mapping.get("projection"), dict) else None
    if projection is not None:
        from rhizome.projection.metadata import validate_projection_metadata

        validation = validate_projection_metadata(projection)
        if validation.errors:
            details = "; ".join(f"{err.path}: {err.message}" for err in validation.errors)
            raise ValueError(f"edge.projection invalid: {details}")
        projection = validation.value
    meta_raw = mapping.get("meta")
    if meta_raw is not None and not isinstance(meta_raw, dict):
        raise ValueError("edge.meta must be a mapping")
    meta = dict(meta_raw) if isinstance(meta_raw, dict) else None
    return ProposedEdge(id=edge_id, type=edge_type, from_id=from_id, to_id=to_id, role=role, projection=projection, meta=meta)


def _coerce_bundle(mapping: Dict[str, object]) -> Bundle:
    bundle_id = mapping.get("id")
    name = mapping.get("name")
    nodes_raw = mapping.get("nodes", [])
    edges_raw = mapping.get("edges", [])
    events_raw = mapping.get("events", [])
    metadata = mapping.get("metadata", {}) or {}
    if not isinstance(bundle_id, str):
        raise ValueError("bundle.id must be a string")
    if name is not None and not isinstance(name, str):
        raise ValueError("bundle.name must be a string when provided")
    if not isinstance(nodes_raw, list):
        raise ValueError("bundle.nodes must be a list")
    if not isinstance(edges_raw, list):
        raise ValueError("bundle.edges must be a list")
    if not isinstance(events_raw, list):
        raise ValueError("bundle.events must be a list")
    if not isinstance(metadata, dict):
        raise ValueError("bundle.metadata must be a mapping")
    nodes = [str(n) for n in nodes_raw]
    edges = [str(e) for e in edges_raw]
    events = [str(e) for e in events_raw]
    return Bundle(id=bundle_id, name=name, nodes=nodes, edges=edges, events=events, metadata=metadata)


def proposal_from_dict(data: Dict[str, object]) -> ProposalView:
    """Parse a raw mapping into a ProposalView.

    Expected shape:
    {
        "bundle": {...},
        "nodes": [<node-mapping>],
        "edges": [<edge-mapping>],
    }
    """

    bundle_raw = data.get("bundle")
    nodes_raw = data.get("nodes", [])
    edges_raw = data.get("edges", [])
    if not isinstance(bundle_raw, dict):
        raise ValueError("proposal missing 'bundle' mapping")
    if not isinstance(nodes_raw, list):
        raise ValueError("proposal.nodes must be a list")
    if not isinstance(edges_raw, list):
        raise ValueError("proposal.edges must be a list")

    bundle = _coerce_bundle(bundle_raw)

    nodes: Dict[str, Node] = {}
    for item in nodes_raw:
        if not isinstance(item, dict):
            raise ValueError("proposal.nodes entries must be mappings")
        try:
            node = node_from_dict(item)
        except NodeValidationError as exc:
            raise ValueError(f"invalid node in proposal: {exc}") from exc
        if node.id in nodes:
            raise ValueError(f"duplicate node id in proposal: {node.id}")
        nodes[node.id] = node

    edges: Dict[str, ProposedEdge] = {}
    for item in edges_raw:
        if not isinstance(item, dict):
            raise ValueError("proposal.edges entries must be mappings")
        edge = _edge_from_dict(item)
        if edge.id in edges:
            raise ValueError(f"duplicate edge id in proposal: {edge.id}")
        edges[edge.id] = edge

    return ProposalView(bundle=bundle, nodes=nodes, edges=edges)


def coerce_proposal(proposal: object) -> ProposalView:
    """Accept either a BundleProposal or raw mapping."""

    if isinstance(proposal, ProposalView):
        return proposal
    if hasattr(proposal, "bundle") and hasattr(proposal, "nodes") and hasattr(proposal, "edges"):
        bundle_obj = getattr(proposal, "bundle")
        if not isinstance(bundle_obj, Bundle):
            raise ValueError("proposal.bundle must be a Bundle")
        nodes_list = getattr(proposal, "nodes")
        edges_list = getattr(proposal, "edges")
        if not isinstance(nodes_list, list):
            raise ValueError("proposal.nodes must be a list")
        if not isinstance(edges_list, list):
            raise ValueError("proposal.edges must be a list")
        return proposal_from_dict({"bundle": bundle_obj.__dict__, "nodes": nodes_list, "edges": edges_list})
    if isinstance(proposal, dict):
        return proposal_from_dict(proposal)
    raise ValueError("unsupported proposal type")


def _resolve_with_projection_uuid(target: str, *, by_id: Dict[str, Node], by_uuid: Dict[str, Node]) -> Optional[str]:
    """Return the resolved node id, preferring projection uuid matches when ids differ."""

    node = by_uuid.get(target)
    if node:
        return node.id
    if target in by_id:
        return target
    return None


def validate_bundle(proposal: ProposalView, canonical: BackboneGraph) -> List[ValidationMessage]:
    """Validate a proposal against canonical state."""

    messages: List[ValidationMessage] = []

    by_uuid = index_by_projection_uuid(canonical.nodes.values())
    by_uuid.update(index_by_projection_uuid(proposal.nodes.values()))

    # Projection UUID stability: proposal/canonical cannot disagree on the same uuid.
    uuid_to_node: Dict[str, str] = {}
    for node in canonical.nodes.values():
        hints = getattr(node.meta, "projection_hints", {}) or {}
        uuid_val = hints.get("uuid")
        if isinstance(uuid_val, str):
            uuid_to_node[uuid_val] = node.id
    for node in proposal.nodes.values():
        hints = getattr(node.meta, "projection_hints", {}) or {}
        uuid_val = hints.get("uuid")
        if not isinstance(uuid_val, str):
            continue
        existing = uuid_to_node.get(uuid_val)
        if existing is None:
            uuid_to_node[uuid_val] = node.id
            continue
        if existing != node.id:
            messages.append(
                ValidationMessage(
                    level="ERROR",
                    bucket="canonical_conflict",
                    text=f"projection uuid '{uuid_val}' already claimed by node '{existing}' (saw '{node.id}')",
                )
            )

    # Bundle membership sanity.
    bundle_node_ids = set(proposal.bundle.nodes)
    bundle_edge_ids = set(proposal.bundle.edges)
    for node_id in bundle_node_ids:
        if node_id not in proposal.nodes and node_id not in canonical.nodes and node_id not in by_uuid:
            messages.append(
                ValidationMessage(
                    level="ERROR",
                    bucket="internal_inconsistent",
                    text=f"bundle lists node '{node_id}' but proposal/canonical state is missing it",
                )
            )
    for node_id, node in proposal.nodes.items():
        declared = node_id in bundle_node_ids
        uuid_hint = None
        hints = getattr(node.meta, "projection_hints", None)
        if isinstance(hints, dict):
            uuid_val = hints.get("uuid")
            if isinstance(uuid_val, str):
                uuid_hint = uuid_val
        if declared or (uuid_hint and uuid_hint in bundle_node_ids):
            continue
        messages.append(
            ValidationMessage(
                level="ERROR",
                bucket="internal_inconsistent",
                text=f"proposal includes node '{node_id}' not declared in bundle.nodes",
            )
        )

    for edge_id in bundle_edge_ids:
        if edge_id not in proposal.edges and edge_id not in canonical.edges:
            messages.append(
                ValidationMessage(
                    level="ERROR",
                    bucket="internal_inconsistent",
                    text=f"bundle lists edge '{edge_id}' but proposal/canonical state is missing it",
                )
            )
    for edge_id in proposal.edges:
        if edge_id not in bundle_edge_ids:
            messages.append(
                ValidationMessage(
                    level="ERROR",
                    bucket="internal_inconsistent",
                    text=f"proposal includes edge '{edge_id}' not declared in bundle.edges",
                )
            )

    # Edge endpoints and cycle detection.
    semantic_adjacency: Dict[str, set[str]] = {}
    for edge in canonical.edges.values():
        if edge.type != "semantic":
            continue
        semantic_adjacency.setdefault(edge.from_id, set()).add(edge.to_id)

    def _would_cycle(src: str, dst: str) -> bool:
        stack = [dst]
        visited: set[str] = set()
        while stack:
            current = stack.pop()
            if current == src:
                return True
            if current in visited:
                continue
            visited.add(current)
            for neighbor in semantic_adjacency.get(current, ()):
                if neighbor not in visited:
                    stack.append(neighbor)
        return False

    by_uuid = index_by_projection_uuid(canonical.nodes.values())
    by_uuid.update(index_by_projection_uuid(proposal.nodes.values()))

    allowed_edge_types = {"semantic", "annotation", "layout", "meta"}
    section_parent: Dict[str, str] = {}
    section_children: Dict[str, set[str]] = {}

    for edge in proposal.edges.values():
        if edge.type not in allowed_edge_types:
            messages.append(
                ValidationMessage(
                    level="ERROR",
                    bucket="internal_inconsistent",
                    text=f"edge '{edge.id}' has unsupported type '{edge.type}'",
                )
            )
            continue

        # Endpoint existence: must be in proposal or canonical (by id or projection uuid).
        from_resolved = _resolve_with_projection_uuid(edge.from_id, by_id=proposal.nodes | canonical.nodes, by_uuid=by_uuid)
        to_resolved = _resolve_with_projection_uuid(edge.to_id, by_id=proposal.nodes | canonical.nodes, by_uuid=by_uuid)
        if from_resolved is None:
            messages.append(
                ValidationMessage(
                    level="ERROR",
                    bucket="internal_inconsistent",
                    text=f"edge '{edge.id}' references missing from_id '{edge.from_id}'",
                )
            )
            continue
        if to_resolved is None:
            messages.append(
                ValidationMessage(
                    level="ERROR",
                    bucket="internal_inconsistent",
                    text=f"edge '{edge.id}' references missing to_id '{edge.to_id}'",
                )
            )
            continue

        from_node = proposal.nodes.get(from_resolved) or canonical.nodes.get(from_resolved)
        to_node = proposal.nodes.get(to_resolved) or canonical.nodes.get(to_resolved)
        if edge.type == "semantic":
            if _would_cycle(edge.from_id, edge.to_id):
                messages.append(
                    ValidationMessage(
                        level="ERROR",
                        bucket="canonical_conflict",
                        text=f"semantic edge {edge.from_id} -> {edge.to_id} would introduce a cycle",
                    )
                )
                continue
            semantic_adjacency.setdefault(edge.from_id, set()).add(edge.to_id)
        elif edge.type == "annotation":
            if edge.role == "section":
                parent = edge.from_id
                child = edge.to_id
                if child in section_parent and section_parent[child] != parent:
                    messages.append(
                        ValidationMessage(
                            level="ERROR",
                            bucket="internal_inconsistent",
                            text=f"annotation section edge '{edge.id}' would give '{child}' multiple parents ({section_parent[child]}, {parent})",
                        )
                    )
                section_parent.setdefault(child, parent)
                section_children.setdefault(parent, set()).add(child)

    # Edge collisions with canonical state.
    for edge_id, edge in proposal.edges.items():
        if edge_id not in canonical.edges:
            continue
        existing = canonical.edges[edge_id]
        if (
            existing.type != edge.type
            or existing.from_id != edge.from_id
            or existing.to_id != edge.to_id
            or existing.role != edge.role
        ):
            messages.append(
                ValidationMessage(
                    level="ERROR",
                    bucket="canonical_conflict",
                    text=f"edge '{edge_id}' collides with canonical edge of the same id",
                )
            )

    # Section tree cycle detection (annotation section edges should form a tree).
    def _section_cycle(start: str, parent_map: Dict[str, str]) -> bool:
        seen: set[str] = set()
        current = start
        while current in parent_map:
            if current in seen:
                return True
            seen.add(current)
            current = parent_map[current]
        return False

    for child in section_parent:
        if _section_cycle(child, section_parent):
            messages.append(
                ValidationMessage(
                    level="ERROR",
                    bucket="internal_inconsistent",
                    text=f"annotation section edges introduce a cycle involving '{child}'",
                )
            )
            break

    return messages


def _node_to_mapping(node: Node) -> Dict[str, object]:
    return {
        "type": node.type,
        "id": node.id,
        **({"name": node.name} if node.name is not None else {}),
        "semantic": {
            "inputs": [
                {
                    "name": port.name,
                    **({"type": port.type} if port.type is not None else {}),
                    **({"description": port.description} if port.description is not None else {}),
                }
                for port in node.semantic.inputs
            ],
            "outputs": [
                {
                    "name": port.name,
                    **({"type": port.type} if port.type is not None else {}),
                    **({"description": port.description} if port.description is not None else {}),
                }
                for port in node.semantic.outputs
            ],
            "edges": [
                {"kind": edge.kind, "to": edge.to, **({"role": edge.role} if edge.role is not None else {})}
                for edge in node.semantic.edges
            ],
        },
        "body": {"format": node.body.format, "content": node.body.content},
        "meta": {
            "tags": list(node.meta.tags),
            **({"created": node.meta.created} if node.meta.created is not None else {}),
            **({"modified": node.meta.modified} if node.meta.modified is not None else {}),
            **({"order": node.meta.order} if node.meta.order is not None else {}),
            **({"projection_hints": node.meta.projection_hints} if getattr(node.meta, "projection_hints", None) else {}),
        },
    }


def _emit_events(
    proposal: ProposalView,
    canonical: BackboneGraph,
    *,
    actor: Optional[str],
    context: Optional[str],
    timestamp: Optional[str],
) -> List[EventDict]:
    ts = timestamp or _now_iso()
    events: List[EventDict] = []
    uuid_map = {uuid: node.id for uuid, node in index_by_projection_uuid(proposal.nodes.values()).items()}

    # Nodes: updates first to ensure edges always point at present nodes.
    for node_id in sorted(proposal.nodes):
        node = proposal.nodes[node_id]
        payload = {"node": _node_to_mapping(node)}
        if node_id in canonical.nodes:
            existing_payload = _node_to_mapping(canonical.nodes[node_id])
            if existing_payload == payload["node"]:
                continue  # No-op update; skip event.
            payload["prior_id"] = node_id
            etype = "node_updated"
        else:
            etype = "node_created"
        events.append(
            {
                "id": random_uuid(),
                "ts": ts,
                "type": etype,
                "actor": actor,
                "context": context,
                "prev": None,
                "hash": "",
                "payload": payload,
            }
        )

    for edge_id in sorted(proposal.edges):
        edge = proposal.edges[edge_id]
        if edge_id in canonical.edges:
            continue  # Collision handled in validation; identical edges become no-op.
        from_id = uuid_map.get(edge.from_id, edge.from_id)
        to_id = uuid_map.get(edge.to_id, edge.to_id)
        normalized_role = edge.role.strip() if edge.role else None
        if edge.type == "annotation" and normalized_role in PROVENANCE_EDGE_ROLES:
            edge_mapping = build_provenance_edge_mapping(
                ProvenanceEdgeInput(
                    edge_id=edge.id,
                    from_id=from_id,
                    to_id=to_id,
                    role=edge.role,
                    projection=edge.projection,
                    meta=edge.meta,
                )
            )
        else:
            edge_mapping = {
                "id": edge.id,
                "type": edge.type,
                "from": from_id,
                "to": to_id,
                **({"role": edge.role} if edge.role is not None else {}),
                **({"projection": edge.projection} if edge.projection else {}),
                **({"meta": edge.meta} if edge.meta else {}),
            }
        events.append(
            {
                "id": random_uuid(),
                "ts": ts,
                "type": "edge_created",
                "actor": actor,
                "context": context,
                "prev": None,
                "hash": "",
                "payload": {"edge": edge_mapping},
            }
        )

    return events


def plan_bundle_acceptance(
    proposal: object,
    canonical: BackboneGraph,
    *,
    actor: Optional[str] = None,
    context: Optional[str] = None,
    timestamp: Optional[str] = None,
) -> BundleAcceptanceResult:
    """Validate a proposal and, if valid, produce events to append.

    The returned result is atomic: when ``result.valid`` is ``False`` the
    ``events`` list is empty.
    """

    try:
        parsed = coerce_proposal(proposal)
    except ValueError as exc:
        message = ValidationMessage(level="ERROR", bucket="internal_inconsistent", text=f"invalid proposal: {exc}")
        empty = ProposalView(bundle=Bundle(id="invalid", name=None, nodes=[], edges=[], events=[], metadata={}), nodes={}, edges={})
        return BundleAcceptanceResult(proposal=empty, messages=[message], events=[])
    messages = validate_bundle(parsed, canonical)
    events: List[EventDict] = []
    if not any(m.level == "ERROR" for m in messages):
        events = _emit_events(parsed, canonical, actor=actor, context=context, timestamp=timestamp)
    return BundleAcceptanceResult(proposal=parsed, messages=messages, events=events)
