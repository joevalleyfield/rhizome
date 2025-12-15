"""Simple flow instantiation loop.

This module implements a minimal "spec → instances → events → graph" loop:

- Load a YAML flow spec that references existing definition nodes.
- Generate instance nodes and semantic edges from the spec.
- Emit deterministic ``node_created`` / ``edge_created`` events to a JSONL log.
- Return the events for immediate use (e.g., replay into ``BackboneGraph``).
"""

from __future__ import annotations

from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

import yaml

from rhizome.event_log import EventDict, EventLogEntry, replay_events
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.identity import URL_NAMESPACE, stable_uuid
from rhizome.nodes import BodySection, MetaSection, Node, SemanticSection, load_node
from rhizome.provenance import PROVENANCE_EDGE_ROLES, ProvenanceEdgeInput, build_provenance_edge_mapping
from rhizome.projection.identity import anchor_uuid, tag_for_origin
from rhizome.projection.metadata import validate_projection_hints, validate_projection_metadata
from rhizome.tools.recompute import apply_batch

TOOL_NAME = "flow_instantiation"
TOOL_VERSION = "0.1.0"


def build_flow(spec_path: Path, output_dir: Path) -> List[EventDict]:
    """Build a flow from ``spec_path`` into ``output_dir``.

    The spec format is intentionally small and deterministic:

    ```yaml
    definitions_dir: examples/simple_flow
    timestamp: "2025-01-01T00:00:00Z"   # optional deterministic timestamp

    nodes:
      - id: flow-story-1
        ref: user_story
      - id: flow-compute-1
        ref: compute_velocity
      - id: flow-seq-1
        ref: sequence_operator

    edges:
      - id: edge-first
        type: semantic
        from: flow-seq-1
        to: flow-story-1
        role: first
      - id: edge-second
        type: semantic
        from: flow-seq-1
        to: flow-compute-1
        role: second
    ```
    """

    spec = _load_spec(spec_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    events_path = output_dir / "events.jsonl"
    if events_path.exists():
        events_path.unlink()

    definitions_dir = _resolve_definitions_dir(spec_path, spec.get("definitions_dir", ""))
    ts = spec.get("timestamp") or datetime.now(timezone.utc).isoformat()

    projection_path = canonical_projection_path(spec_path)
    instance_nodes, anchor_to_uuid = _instantiate_nodes(spec["nodes"], definitions_dir, output_dir, projection_path)
    uuid_to_anchor = {uuid_val: anchor for anchor, uuid_val in anchor_to_uuid.items()}
    edges = spec.get("edges", [])

    events: List[EventDict] = []
    for node in instance_nodes:
        anchor = uuid_to_anchor[node.id]
        events.append(
            _make_event(
                ts=ts,
                etype="node_created",
                payload={"node": _node_to_mapping(node)},
                seed=f"node:{node.id}",
                metadata=_projection_metadata(path=projection_path, anchor=anchor),
            )
        )
    seen_edge_ids: set[str] = set()
    for edge in edges:
        edge_anchor = edge["id"] if isinstance(edge, dict) else str(edge)
        if edge_anchor in seen_edge_ids:
            raise ValueError(f"duplicate edge id in flow spec: {edge_anchor}")
        seen_edge_ids.add(edge_anchor)
        edge_metadata = _projection_metadata(path=projection_path, anchor=edge_anchor)
        events.append(
            _make_event(
                ts=ts,
                etype="edge_created",
                payload={"edge": _edge_payload(edge, projection_path, anchor_to_uuid)},
                seed=f"edge:{edge['id']}",
                metadata=edge_metadata,
            )
        )

    # Validate against reducer invariants before writing fixtures.
    entries = [EventLogEntry.from_dict(evt) for evt in events]
    try:
        reduce_events(BackboneGraph(), entries)
    except Exception as exc:  # pragma: no cover - surfaced as test failure
        raise ValueError(f"flow instantiation failed reducer validation: {exc}") from exc

    events_path = output_dir / "events.jsonl"
    stamped: List[EventDict] = []
    for raw in events:
        event = dict(raw)
        metadata = event.get("metadata") or {}
        if not isinstance(metadata, dict):
            raise ValueError("flow event metadata must be an object")
        metadata.setdefault("tool", TOOL_NAME)
        metadata.setdefault("version", TOOL_VERSION)
        event["metadata"] = metadata
        event["actor"] = event.get("actor") or TOOL_NAME
        stamped.append(event)

    result = apply_batch(events_path, stamped, preview=False, allowed_actors=[TOOL_NAME], allowed_tools=[TOOL_NAME])
    if result.get("status") != "ok":
        raise ValueError(f"flow build failed porcelain apply: {result}")

    written = list(replay_events(events_path))
    return [evt.to_dict() for evt in written]


# Helpers


def _load_spec(spec_path: Path) -> Dict[str, object]:
    raw = yaml.safe_load(spec_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("flow spec must be a mapping")
    if "nodes" not in raw or not isinstance(raw["nodes"], list):
        raise ValueError("flow spec must include a 'nodes' list")
    if "edges" in raw and not isinstance(raw["edges"], list):
        raise ValueError("flow spec 'edges' must be a list when present")
    return raw


def _resolve_definitions_dir(spec_path: Path, value: object) -> Path:
    """Resolve the definitions directory relative to the spec or repo root."""
    if not isinstance(value, str):
        raise ValueError("definitions_dir must be a string")

    candidate = (spec_path.parent / value).resolve()
    if candidate.exists():
        return candidate

    # Fallback: resolve relative to repo root (assumed to contain README.md).
    for parent in spec_path.resolve().parents:
        if (parent / "README.md").exists():
            alt = (parent / value).resolve()
            if alt.exists():
                return alt
    for parent in [Path.cwd(), *Path.cwd().parents]:
        if (parent / "README.md").exists():
            alt = (parent / value).resolve()
            if alt.exists():
                return alt

    raise FileNotFoundError(f"definitions_dir path not found: {value}")


def canonical_projection_path(spec_path: Path) -> str:
    """Canonicalize the projection path for identity derivation.

    Prefer a path relative to the repository root (containing README.md) so
    flow identities remain stable across machines; fall back to the absolute
    resolved path when no root can be inferred.
    """

    resolved = spec_path.resolve()
    for parent in resolved.parents:
        if (parent / "README.md").exists():
            try:
                return str(resolved.relative_to(parent))
            except ValueError:
                break
    return str(resolved)


def _instantiate_nodes(
    nodes_spec: Iterable[Dict[str, object]], definitions_dir: Path, output_dir: Path, projection_path: str
) -> Tuple[List[Node], Dict[str, str]]:
    instance_nodes: List[Node] = []
    anchor_to_uuid: Dict[str, str] = {}
    projection_tag = tag_for_origin("flow")
    for entry in nodes_spec:
        if not isinstance(entry, dict):
            raise ValueError("nodes entries must be mappings")
        node_id = entry.get("id")
        ref = entry.get("ref")
        if not isinstance(node_id, str) or not isinstance(ref, str):
            raise ValueError("nodes entries require 'id' and 'ref' strings")
        if node_id in anchor_to_uuid:
            raise ValueError(f"duplicate node id in flow spec: {node_id}")

        definition_path = (definitions_dir / f"{ref}.yaml").resolve()
        definition = load_node(definition_path)

        # Instance nodes reuse ports but omit embedded edges for clarity.
        semantic = SemanticSection(
            inputs=list(definition.semantic.inputs),
            outputs=list(definition.semantic.outputs),
            edges=[],
        )
        body = BodySection(format=definition.body.format, content=entry.get("body", definition.body.content))
        hint_uuid = anchor_uuid("flow", projection_path, node_id)
        anchor_to_uuid[node_id] = hint_uuid
        projection_hints = {
            "source": "flow",
            "path": projection_path,
            "anchor": node_id,
            "slug": node_id,
            "uuid": hint_uuid,
        }
        hints_validation = validate_projection_hints(projection_hints)
        if hints_validation.errors:
            details = "; ".join(f"{err.path}: {err.message}" for err in hints_validation.errors)
            raise ValueError(f"invalid projection hints for node {node_id}: {details}")
        tags = [projection_tag, *[t for t in definition.meta.tags if t != projection_tag]]
        meta = MetaSection(
            tags=tags,
            created=None,
            modified=None,
            projection_hints=hints_validation.value,
        )
        instance = Node(
            type="instance",
            id=hint_uuid,
            name=entry.get("name", definition.name),
            semantic=semantic,
            body=body,
            meta=meta,
        )

        # Persist instance for transparency/debugging.
        node_path = output_dir / f"node_{node_id}.yaml"
        _dump_node_mapping(_node_to_mapping(instance), node_path)
        instance_nodes.append(instance)
    return instance_nodes, anchor_to_uuid


def _make_event(*, ts: str, etype: str, payload: Dict[str, object], seed: str, metadata: Optional[Dict[str, object]] = None) -> EventDict:
    return {
        "id": stable_uuid(URL_NAMESPACE, seed),
        "ts": ts,
        "type": etype,
        "actor": TOOL_NAME,
        "context": None,
        "metadata": metadata,
        "prev": None,
        "hash": "",
        "payload": payload,
    }


def _projection_metadata(*, path: str, anchor: Optional[str]) -> Dict[str, object]:
    raw = {"origin": "flow", "path": path}
    if anchor:
        raw.update({"anchor": anchor, "uuid": anchor_uuid("flow", path, anchor)})
    validation = validate_projection_metadata(raw, canonical_origin_key="origin")
    if validation.errors:
        details = "; ".join(f"{err.path}: {err.message}" for err in validation.errors)
        raise ValueError(f"invalid flow projection metadata: {details}")
    return {"projection": validation.value}


def _edge_payload(edge_spec: Dict[str, object], projection_path: str, anchor_to_uuid: Dict[str, str]) -> Dict[str, object]:
    edge_id = edge_spec.get("id")
    from_id = edge_spec.get("from")
    to_id = edge_spec.get("to")
    edge_type = edge_spec.get("type", "semantic")
    role = edge_spec.get("role")
    meta_raw = edge_spec.get("meta")

    for key, val in (("id", edge_id), ("from", from_id), ("to", to_id)):
        if not isinstance(val, str) or not val:
            raise ValueError(f"edge entry missing/invalid '{key}'")

    if from_id not in anchor_to_uuid or to_id not in anchor_to_uuid:
        raise ValueError("edge references unknown node id")

    if meta_raw is not None and not isinstance(meta_raw, dict):
        raise ValueError("edge entry 'meta' must be a mapping")
    meta = dict(meta_raw) if isinstance(meta_raw, dict) else None
    projection_metadata = _projection_metadata(path=projection_path, anchor=edge_id)
    projection_value = projection_metadata["projection"]
    normalized_role = role.strip() if isinstance(role, str) else None
    edge_type_str = edge_type if isinstance(edge_type, str) else "semantic"

    if edge_type_str == "annotation" and normalized_role in PROVENANCE_EDGE_ROLES:
        return build_provenance_edge_mapping(
            ProvenanceEdgeInput(
                edge_id=edge_id,
                from_id=anchor_to_uuid[from_id],
                to_id=anchor_to_uuid[to_id],
                role=normalized_role,
                projection=projection_value,
                meta=meta,
            )
        )

    edge: Dict[str, object] = {
        "id": edge_id,
        "type": edge_type_str,
        "from": anchor_to_uuid[from_id],
        "to": anchor_to_uuid[to_id],
        "projection": projection_value,
    }
    if normalized_role:
        edge["role"] = normalized_role
    if meta:
        edge["meta"] = meta
    return edge


def _node_to_mapping(node: Node) -> Dict[str, object]:
    """Convert a Node dataclass to the canonical mapping used in events/files."""
    data: Dict[str, object] = {
        "type": node.type,
        "id": node.id,
        "name": node.name,
        "semantic": {
            "inputs": [asdict(port) for port in node.semantic.inputs],
            "outputs": [asdict(port) for port in node.semantic.outputs],
            "edges": [asdict(edge) for edge in node.semantic.edges],
        },
        "body": {
            "format": node.body.format,
            "content": node.body.content,
        },
        "meta": {
            "tags": list(node.meta.tags),
            **({"created": node.meta.created} if node.meta.created else {}),
            **({"modified": node.meta.modified} if node.meta.modified else {}),
            **({"projection_hints": node.meta.projection_hints} if getattr(node.meta, "projection_hints", None) else {}),
        },
    }
    if data["name"] is None:
        del data["name"]
    return data


def _dump_node_mapping(mapping: Dict[str, object], path: Path) -> None:
    path.write_text(
        yaml.safe_dump(
            mapping,
            sort_keys=False,
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
