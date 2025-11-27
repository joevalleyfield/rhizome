"""Schema v0 node loader and validator.

This module implements a minimal loader for canonical node files as defined
in ``schema/node.md``. It focuses on deterministic, explicit structure and
performs lightweight validation of the top-level fields.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml


class NodeValidationError(ValueError):
    """Raised when a node file does not conform to Schema v0."""


@dataclass
class Port:
    """Represents a semantic input or output port on a node."""

    name: str
    type: Optional[str] = None
    description: Optional[str] = None


@dataclass
class SemanticEdge:
    """Represents a single embedded edge in a node."""

    kind: str
    to: str
    role: Optional[str] = None
    path: Optional[str] = None


@dataclass
class SemanticSection:
    """Semantic section of a node (inputs, outputs, edges)."""

    inputs: List[Port]
    outputs: List[Port]
    edges: List[SemanticEdge]


@dataclass
class BodySection:
    """Body section of a node (format and free-form content or structured data)."""

    format: str
    content: Any


@dataclass
class MetaSection:
    """Metadata section for a node (tags and timestamps)."""

    tags: List[str]
    created: Optional[str] = None
    modified: Optional[str] = None
    role: Optional[str] = None
    state: Optional[str] = None
    thread: Optional[str] = None
    projection_hints: Optional[Dict[str, Optional[str]]] = None
    order: Optional[object] = None  # int or mapping with position/key
    lineage: Optional[Dict[str, Optional[str]]] = None


@dataclass
class Node:
    """In-memory representation of a Schema v0 node."""

    type: str
    id: str
    name: Optional[str]
    semantic: SemanticSection
    body: BodySection
    meta: MetaSection


ALLOWED_NODE_TYPES = {"definition", "instance", "annotation"}
ALLOWED_EMBEDDED_EDGE_KINDS = {"semantic", "annotation", "layout"}


def _expect_mapping(data: object, context: str) -> Dict[str, object]:
    if not isinstance(data, dict):  # type: ignore[unreachable]
        raise NodeValidationError(f"{context} must be a mapping")
    return data  # type: ignore[return-value]


def _parse_ports(raw_list: object, context: str) -> List[Port]:
    if raw_list is None:
        return []
    if not isinstance(raw_list, list):
        raise NodeValidationError(f"{context} must be a list")
    ports: List[Port] = []
    for item in raw_list:
        if not isinstance(item, dict):
            raise NodeValidationError(f"{context} entries must be mappings")
        name = item.get("name")
        if not isinstance(name, str) or not name:
            raise NodeValidationError(f"{context} entries must have non-empty 'name'")
        port_type = item.get("type")
        description = item.get("description")
        ports.append(
            Port(
                name=name,
                type=str(port_type) if isinstance(port_type, str) else None,
                description=str(description) if isinstance(description, str) else None,
            )
        )
    return ports


def _parse_edges(raw_list: object) -> List[SemanticEdge]:
    if raw_list is None:
        return []
    if not isinstance(raw_list, list):
        raise NodeValidationError("semantic.edges must be a list")
    edges: List[SemanticEdge] = []
    for item in raw_list:
        if not isinstance(item, dict):
            raise NodeValidationError("semantic.edges entries must be mappings")
        kind = item.get("kind", "semantic")
        to = item.get("to")
        if kind not in ALLOWED_EMBEDDED_EDGE_KINDS:
            raise NodeValidationError("embedded edges must have a supported kind")
        if not isinstance(to, str) or not to:
            raise NodeValidationError("semantic.edges entries must have non-empty 'to'")
        role = item.get("role")
        path = item.get("path")
        edges.append(
            SemanticEdge(
                kind=kind,
                to=to,
                role=str(role) if isinstance(role, str) else None,
                path=str(path) if isinstance(path, str) else None,
            )
        )
    return edges


def _parse_semantic(raw: object) -> SemanticSection:
    mapping = _expect_mapping(raw, "semantic")
    inputs = _parse_ports(mapping.get("inputs"), "semantic.inputs")
    outputs = _parse_ports(mapping.get("outputs"), "semantic.outputs")
    edges = _parse_edges(mapping.get("edges"))
    return SemanticSection(inputs=inputs, outputs=outputs, edges=edges)


def _parse_body(raw: object) -> BodySection:
    mapping = _expect_mapping(raw, "body")
    fmt = mapping.get("format")
    content = mapping.get("content")
    if not isinstance(fmt, str) or not fmt:
        raise NodeValidationError("body.format must be a non-empty string")
    if not isinstance(content, (str, dict, list)):
        raise NodeValidationError("body.content must be a string, list, or mapping")
    return BodySection(format=fmt, content=content)


def _parse_meta(raw: object) -> MetaSection:
    mapping = _expect_mapping(raw, "meta")
    tags_raw = mapping.get("tags", [])
    if not isinstance(tags_raw, list):
        raise NodeValidationError("meta.tags must be a list")
    tags: List[str] = []
    for tag in tags_raw:
        if not isinstance(tag, str):
            raise NodeValidationError("meta.tags entries must be strings")
        tags.append(tag)
    created = mapping.get("created")
    modified = mapping.get("modified")
    role = mapping.get("role")
    state = mapping.get("state")
    thread = mapping.get("thread")

    projection_hints_raw = mapping.get("projection_hints")
    projection_hints: Optional[Dict[str, Optional[str]]] = None
    if projection_hints_raw is not None:
        if not isinstance(projection_hints_raw, dict):
            raise NodeValidationError("meta.projection_hints must be a mapping")
        projection_hints = {}
        for key in ("source", "path", "anchor"):
            value = projection_hints_raw.get(key)
            if value is not None and not isinstance(value, str):
                raise NodeValidationError(f"meta.projection_hints.{key} must be a string if provided")
            projection_hints[key] = value if isinstance(value, str) else None

    order_raw = mapping.get("order")
    order: Optional[object] = None
    if order_raw is not None:
        if isinstance(order_raw, int):
            order = order_raw
        elif isinstance(order_raw, dict):
            position = order_raw.get("position")
            key = order_raw.get("key")
            if position is not None and not isinstance(position, int):
                raise NodeValidationError("meta.order.position must be an integer if provided")
            if key is not None and not isinstance(key, str):
                raise NodeValidationError("meta.order.key must be a string if provided")
            cleaned: Dict[str, object] = {}
            if position is not None:
                cleaned["position"] = position
            if key is not None:
                cleaned["key"] = key
            order = cleaned if cleaned else None
        else:
            raise NodeValidationError("meta.order must be an integer or mapping")

    lineage_raw = mapping.get("lineage")
    lineage: Optional[Dict[str, Optional[str]]] = None
    if lineage_raw is not None:
        if not isinstance(lineage_raw, dict):
            raise NodeValidationError("meta.lineage must be a mapping")
        parent = lineage_raw.get("parent")
        thread_ref = lineage_raw.get("thread")
        if parent is not None and not isinstance(parent, str):
            raise NodeValidationError("meta.lineage.parent must be a string if provided")
        if thread_ref is not None and not isinstance(thread_ref, str):
            raise NodeValidationError("meta.lineage.thread must be a string if provided")
        lineage = {}
        if parent is not None:
            lineage["parent"] = parent
        if thread_ref is not None:
            lineage["thread"] = thread_ref

    return MetaSection(
        tags=tags,
        created=str(created) if isinstance(created, str) else None,
        modified=str(modified) if isinstance(modified, str) else None,
        role=str(role) if isinstance(role, str) else None,
        state=str(state) if isinstance(state, str) else None,
        thread=str(thread) if isinstance(thread, str) else None,
        projection_hints=projection_hints,
        order=order,
        lineage=lineage,
    )


def load_node(path: Path) -> Node:
    """Load and validate a node from a YAML file.

    This adheres to the core structure described in ``schema/node.md``. It
    deliberately focuses on structural validation; deeper semantic checks
    (for example, semantic DAG validation) are performed at the graph level.
    """

    raw_data = path.read_text(encoding="utf-8")
    loaded = yaml.safe_load(raw_data)
    mapping = _expect_mapping(loaded, "node")

    node_type = mapping.get("type")
    node_id = mapping.get("id")
    name = mapping.get("name")

    if not isinstance(node_type, str) or node_type not in ALLOWED_NODE_TYPES:
        raise NodeValidationError(
            f"type must be one of {sorted(ALLOWED_NODE_TYPES)}, got {node_type!r}"
        )
    if not isinstance(node_id, str) or not node_id:
        raise NodeValidationError("id must be a non-empty string")
    if name is not None and not isinstance(name, str):
        raise NodeValidationError("name must be a string if provided")

    if "semantic" not in mapping:
        raise NodeValidationError("node must have a 'semantic' section")
    if "body" not in mapping:
        raise NodeValidationError("node must have a 'body' section")
    if "meta" not in mapping:
        raise NodeValidationError("node must have a 'meta' section")

    semantic = _parse_semantic(mapping["semantic"])
    body = _parse_body(mapping["body"])
    meta = _parse_meta(mapping["meta"])

    return Node(
        type=node_type,
        id=node_id,
        name=name if isinstance(name, str) else None,
        semantic=semantic,
        body=body,
        meta=meta,
    )


def node_from_dict(mapping: Dict[str, object]) -> Node:
    """Create a Node from a dictionary (e.g. from JSON)."""
    node_type = mapping.get("type")
    node_id = mapping.get("id")
    name = mapping.get("name")

    if not isinstance(node_type, str) or node_type not in ALLOWED_NODE_TYPES:
        raise NodeValidationError(
            f"type must be one of {sorted(ALLOWED_NODE_TYPES)}, got {node_type!r}"
        )
    if not isinstance(node_id, str) or not node_id:
        raise NodeValidationError("id must be a non-empty string")
    if name is not None and not isinstance(name, str):
        raise NodeValidationError("name must be a string if provided")

    if "semantic" not in mapping:
        raise NodeValidationError("node must have a 'semantic' section")
    if "body" not in mapping:
        raise NodeValidationError("node must have a 'body' section")
    if "meta" not in mapping:
        raise NodeValidationError("node must have a 'meta' section")

    semantic = _parse_semantic(mapping["semantic"])
    body = _parse_body(mapping["body"])
    meta = _parse_meta(mapping["meta"])

    return Node(
        type=node_type,
        id=node_id,
        name=name if isinstance(name, str) else None,
        semantic=semantic,
        body=body,
        meta=meta,
    )


def dump_node(node: Node, path: Path) -> None:
    """Serialize a node to YAML in canonical key order.

    The serialization is deterministic with respect to field ordering and is
    intended primarily for round-trip tests and simple tooling. It preserves
    ``body.content`` exactly as stored on the ``Node`` instance.
    """

    # Top-level keys follow the order defined in schema/node.md.
    data: Dict[str, object] = {
        "type": node.type,
        "id": node.id,
        "name": node.name,
        "semantic": {
            "inputs": [
                {
                    "name": port.name,
                    **({"type": port.type} if port.type is not None else {}),
                    **(
                        {"description": port.description}
                        if port.description is not None
                        else {}
                    ),
                }
                for port in node.semantic.inputs
            ],
            "outputs": [
                {
                    "name": port.name,
                    **({"type": port.type} if port.type is not None else {}),
                    **(
                        {"description": port.description}
                        if port.description is not None
                        else {}
                    ),
                }
                for port in node.semantic.outputs
            ],
            "edges": [
                {
                    "kind": edge.kind,
                    "to": edge.to,
                    **({"role": edge.role} if edge.role is not None else {}),
                    **({"path": edge.path} if edge.path is not None else {}),
                }
                for edge in node.semantic.edges
            ],
        },
        "body": {
            "format": node.body.format,
            "content": node.body.content,
        },
        "meta": {
            "tags": list(node.meta.tags),
            **({"created": node.meta.created} if node.meta.created is not None else {}),
            **(
                {"modified": node.meta.modified}
                if node.meta.modified is not None
                else {}
            ),
            **({"role": node.meta.role} if node.meta.role is not None else {}),
            **({"state": node.meta.state} if node.meta.state is not None else {}),
            **({"thread": node.meta.thread} if node.meta.thread is not None else {}),
            **({"projection_hints": node.meta.projection_hints} if node.meta.projection_hints else {}),
            **({"order": node.meta.order} if node.meta.order is not None else {}),
            **({"lineage": node.meta.lineage} if node.meta.lineage is not None else {}),
        },
    }

    # Remove None-valued top-level name if absent.
    if data["name"] is None:
        del data["name"]

    path.write_text(
        yaml.safe_dump(
            data,
            sort_keys=False,
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
