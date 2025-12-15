"""Helpers for annotation-layer provenance edges."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, Optional

from rhizome.event_log import replay_events
from rhizome.ids import random_uuid
from rhizome.projection.metadata import validate_projection_metadata
from rhizome.tools.recompute import apply_batch

TOOL_NAME = "provenance_cli"
TOOL_VERSION = "0.1.0"

from .graph import GraphEdge

PROVENANCE_EDGE_ROLES = frozenset({"annotates", "derived_from", "executed_from", "references"})


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


@dataclass(frozen=True)
class ProvenanceEdgeInput:
    """Inputs required to construct a provenance edge event."""

    edge_id: str
    from_id: str
    to_id: str
    role: str
    projection: Optional[Dict[str, object]] = None
    meta: Optional[Dict[str, object]] = None


def is_provenance_edge(edge: GraphEdge) -> bool:
    """Return True if the edge encodes a provenance relation in the annotation layer."""

    if edge.type != "annotation":
        return False
    return edge.role in PROVENANCE_EDGE_ROLES if edge.role is not None else False


def validate_provenance_role(role: str | None) -> str:
    """Return the normalized role if it is a supported provenance verb."""

    if role is None:
        raise ValueError("provenance role must be provided")
    normalized = role.strip()
    if not normalized:
        raise ValueError("provenance role must be non-empty")
    if normalized not in PROVENANCE_EDGE_ROLES:
        raise ValueError(f"unsupported provenance role: {normalized}")
    return normalized


def provenance_roles() -> Iterable[str]:
    """Return the canonical provenance edge roles."""

    return tuple(PROVENANCE_EDGE_ROLES)


def _canonical_projection(projection: Optional[Dict[str, object]]) -> Optional[Dict[str, object]]:
    if projection is None:
        return None
    validation = validate_projection_metadata(projection, canonical_origin_key="source")
    if validation.errors:
        details = "; ".join(f"{err.path}: {err.message}" for err in validation.errors)
        raise ValueError(f"invalid provenance projection metadata: {details}")
    return validation.value


def build_provenance_edge_mapping(input: ProvenanceEdgeInput) -> Dict[str, object]:
    """Return a canonical edge record for the given provenance inputs."""

    edge_mapping: Dict[str, object] = {
        "id": input.edge_id,
        "type": "annotation",
        "from": input.from_id,
        "to": input.to_id,
        "role": validate_provenance_role(input.role),
    }
    projection = _canonical_projection(input.projection)
    if projection:
        edge_mapping["projection"] = projection
    if input.meta:
        edge_mapping["meta"] = input.meta
    return edge_mapping


def build_provenance_edge_event(
    input: ProvenanceEdgeInput,
    *,
    actor: Optional[str] = None,
    context: Optional[str] = None,
    ts: Optional[str] = None,
    event_id: Optional[str] = None,
) -> Dict[str, object]:
    """Return an `edge_created` event dict for the provenance edge."""

    return {
        "id": event_id or random_uuid(),
        "ts": ts or _now_iso(),
        "type": "edge_created",
        "actor": actor or TOOL_NAME,
        "context": context,
        "prev": None,
        "hash": "",
        "payload": {"edge": build_provenance_edge_mapping(input)},
    }


def append_provenance_edge_event(log_path: Path, input: ProvenanceEdgeInput, *, actor: Optional[str] = None, context: Optional[str] = None, ts: Optional[str] = None) -> Iterable[Dict[str, object]]:
    """Append a provenance edge event to `log_path` and return the appended records."""

    event = build_provenance_edge_event(input, actor=actor, context=context, ts=ts)
    metadata = event.get("metadata") or {}
    if metadata and not isinstance(metadata, dict):  # pragma: no cover - guardrail
        raise ValueError("provenance metadata must be an object")
    if not isinstance(metadata, dict):
        metadata = {}
    metadata.setdefault("tool", TOOL_NAME)
    metadata.setdefault("version", TOOL_VERSION)
    event["metadata"] = metadata

    result = apply_batch(log_path, [event], preview=False, allowed_actors=[event["actor"]], allowed_tools=[TOOL_NAME])
    if result.get("status") != "ok":  # pragma: no cover - defensive
        raise ValueError(f"failed to append provenance edge: {result}")
    return replay_events(log_path)
