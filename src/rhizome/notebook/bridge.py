"""Notebook Bridge Adapter.

Transforms notebook sessions into Rhizome events with deterministic IDs,
ordering, and projection metadata so the reducer can reconstruct notebook
structure reliably.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, List, Optional

from rhizome.projection.identity import anchor_uuid
from rhizome.projection.metadata import validate_projection_hints, validate_projection_metadata
from rhizome.provenance import ProvenanceEdgeInput, build_provenance_edge_event
from rhizome.provenance import ProvenanceEdgeInput, build_provenance_edge_event


@dataclass
class NotebookCell:
    """A single cell in a notebook."""

    id: str
    cell_type: str  # "code" | "markdown"
    source: str


@dataclass
class NotebookSession:
    """A notebook session containing an ordered list of cells."""

    id: str
    cells: List[NotebookCell] = field(default_factory=list)
    name: Optional[str] = None


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _session_namespace(session_id: str) -> uuid.UUID:
    """Namespace for deterministic IDs tied to a session."""

    return uuid.uuid5(uuid.NAMESPACE_URL, f"rhizome:notebook:{session_id}")


def _event_metadata(session: NotebookSession, anchor: str, *, uuid_hint: Optional[str] = None) -> Dict[str, object]:
    """Common projection/execution metadata for notebook events."""

    projection = {
        "origin": "notebook",
        "path": session.name or session.id,
        "anchor": anchor,
        **({"uuid": uuid_hint} if uuid_hint else {}),
    }
    validation = validate_projection_metadata(projection, canonical_origin_key="origin")
    if validation.errors:
        details = "; ".join(f"{err.path}: {err.message}" for err in validation.errors)
        raise ValueError(f"invalid notebook projection metadata: {details}")
    projection_meta = validation.value

    return {
        "projection": projection_meta,
        "domain": "notebook",
        "continuation": session.id,
        "provenance": "notebook_bridge",
    }


def _session_container_id(session: NotebookSession) -> str:
    return anchor_uuid("notebook", session.id, "session")


def _session_container_node(session: NotebookSession, ts: str) -> Dict[str, object]:
    container_id = _session_container_id(session)
    hints = {
        "source": "notebook",
        "path": session.name or session.id,
        "anchor": session.id,
        "uuid": container_id,
    }
    validation = validate_projection_hints(hints)
    if validation.errors:
        details = "; ".join(f"{err.path}: {err.message}" for err in validation.errors)
        raise ValueError(f"invalid container projection hints: {details}")
    projection_hints = validation.value

    return {
        "type": "annotation",
        "id": container_id,
        "name": session.name or session.id,
        "semantic": {"inputs": [], "outputs": [], "edges": []},
        "body": {"format": "text", "content": f"Notebook {session.name or session.id}"},
        "meta": {
            "tags": ["projection:notebook", "provenance:container"],
            "created": ts,
            "modified": ts,
            "projection_hints": projection_hints,
        },
    }


def _cell_node(cell: NotebookCell, session: NotebookSession, position: int, ts: str) -> Dict[str, object]:
    """Render a notebook cell as an annotation node payload."""

    projection_path = session.name or session.id
    cell_uuid = anchor_uuid("notebook", projection_path, cell.id)
    hints = {
        "source": "notebook",
        "path": projection_path,
        "anchor": cell.id,
        "uuid": cell_uuid,
    }
    validation = validate_projection_hints(hints)
    if validation.errors:
        details = "; ".join(f"{err.path}: {err.message}" for err in validation.errors)
        raise ValueError(f"invalid notebook projection hints: {details}")
    projection_hints = validation.value

    return {
        "type": "annotation",
        "id": cell.id,
        "name": None,
        "semantic": {
            "inputs": [],
            "outputs": [],
            "edges": [],
        },
        "body": {
            "format": "markdown" if cell.cell_type == "markdown" else "python",
            "content": cell.source,
        },
        "meta": {
            "tags": [
                "notebook_cell",
                f"cell_type:{cell.cell_type}",
                f"notebook:{session.id}",
            ],
            "created": ts,
            "modified": ts,
            "order": {"position": position},
            "projection_hints": projection_hints,
        },
    }


def session_to_events(session: NotebookSession, previous: Optional[NotebookSession] = None) -> List[Dict[str, object]]:
    """Transform a notebook session into a list of Rhizome events.

    Generates:
    - node_created / node_updated / node_deleted events for cell lifecycle
    - edge_created events linking cells sequentially (type: annotation, role: next)

    IDs are deterministic based on the session ID, cell IDs, and content to keep
    replays stable.
    """
    events: List[Dict[str, object]] = []
    session_ns = _session_namespace(session.id)
    ts = _now_iso()
    projection_path = session.name or session.id
    container_id = _session_container_id(session)
    if previous is None or previous.id != session.id:
        events.append(
            {
                "id": str(uuid.uuid5(session_ns, "event:node_created:container")),
                "ts": ts,
                "type": "node_created",
                "actor": "notebook_bridge",
                "context": session.id,
                "prev": None,
                "hash": "",
                "payload": {"node": _session_container_node(session, ts)},
            }
        )
    previous_by_id: Dict[str, NotebookCell] = {cell.id: cell for cell in (previous.cells if previous else [])}

    # Handle creates and updates in current order so sequence edges can link.
    prev_cell_id: Optional[str] = None
    for idx, cell in enumerate(session.cells):
        cell_uuid = anchor_uuid("notebook", projection_path, cell.id)
        event_base = {
            "ts": ts,
            "actor": "notebook_bridge",
            "context": session.id,
            "metadata": _event_metadata(session, cell.id, uuid_hint=cell_uuid),
        }

        node_payload = _cell_node(cell, session, idx, ts)
        if cell.id in previous_by_id:
            prior = previous_by_id[cell.id]
            if prior.cell_type != cell.cell_type or prior.source != cell.source:
                events.append(
                    {
                        **event_base,
                        "id": str(uuid.uuid5(session_ns, f"event:node_updated:{cell.id}:{cell.source}")),
                        "type": "node_updated",
                        "payload": {"prior_id": cell.id, "node": node_payload},
                    }
                )
        else:
            events.append(
                {
                    **event_base,
                    "id": str(uuid.uuid5(session_ns, f"event:node_created:{cell.id}:{cell.source}")),
                    "type": "node_created",
                    "payload": {"node": node_payload},
                }
            )
            edge_input = ProvenanceEdgeInput(
                edge_id=str(uuid.uuid5(session_ns, f"edge:cell_ref:{cell.id}")),
                from_id=cell.id,
                to_id=container_id,
                role="references",
                projection={"source": "notebook", "path": projection_path, "anchor": cell.id},
                meta={"tags": ["provenance:notebook"], "created": ts},
            )
            events.append(
                build_provenance_edge_event(
                    edge_input,
                    actor="notebook_bridge",
                    context=session.id,
                    ts=ts,
                    event_id=str(uuid.uuid5(session_ns, f"event:edge_created:container_ref:{cell.id}")),
                )
            )

        if prev_cell_id:
            edge_id = str(uuid.uuid5(session_ns, f"edge:{prev_cell_id}:{cell.id}"))
            events.append(
                {
                    **event_base,
                    "id": str(uuid.uuid5(session_ns, f"event:edge_created:{prev_cell_id}:{cell.id}")),
                    "type": "edge_created",
                    "payload": {
                        "edge": {
                            "id": edge_id,
                            "type": "annotation",
                            "from": prev_cell_id,
                            "to": cell.id,
                            "role": "next",
                            "meta": {
                                "tags": ["notebook_sequence"],
                                "created": ts,
                            },
                        }
                    },
                }
            )

        prev_cell_id = cell.id

    # Handle deletions for cells that disappeared.
    current_ids = {cell.id for cell in session.cells}
    for removed_id in sorted(set(previous_by_id.keys()) - current_ids):
        events.append(
            {
                "id": str(uuid.uuid5(session_ns, f"event:node_deleted:{removed_id}")),
                "ts": ts,
                "type": "node_deleted",
                "actor": "notebook_bridge",
                "context": session.id,
                "metadata": _event_metadata(session, removed_id),
                "payload": {"id": removed_id},
            }
        )

    return events
