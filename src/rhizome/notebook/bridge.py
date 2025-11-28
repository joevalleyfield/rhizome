"""Notebook Bridge Adapter.

This module defines the data structures for a notebook session and the logic to
transform it into a stream of Rhizome events.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, List, Optional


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


def session_to_events(session: NotebookSession) -> List[Dict[str, object]]:
    """Transform a notebook session into a list of Rhizome events.

    Generates:
    - node_created events for each cell (type: annotation)
    - edge_created events linking cells sequentially (role: next)

    IDs are deterministic based on the session ID and cell IDs.
    """
    events: List[Dict[str, object]] = []
    
    # Create a namespace for this session to ensure stability
    # We use the session ID as the seed for the namespace
    session_ns = uuid.uuid5(uuid.NAMESPACE_URL, f"rhizome:session:{session.id}")

    # Track the previous cell ID to create sequence edges
    prev_cell_id: Optional[str] = None

    for idx, cell in enumerate(session.cells):
        # 1. Create the cell node
        # We treat cells as 'annotation' nodes containing the source code/text.
        node_payload = {
            "type": "annotation",
            "id": cell.id,
            "name": None,  # Cells usually don't have names
            "semantic": {
                "inputs": [],
                "outputs": [],
                "edges": [],
            },
            "body": {
                "format": "markdown" if cell.cell_type == "markdown" else "text",
                "content": cell.source,
            },
            "meta": {
                "tags": ["notebook_cell", f"cell_type:{cell.cell_type}", f"notebook:{session.id}"],
                "created": _now_iso(),
                "modified": None,
                "order": {"position": idx},
            },
        }

        # Deterministic event ID for node creation
        event_id = str(uuid.uuid5(session_ns, f"event:node_created:{cell.id}"))

        events.append({
            "id": event_id,
            "ts": _now_iso(),
            "type": "node_created",
            "actor": "notebook_bridge",
            "context": session.id,
            "payload": {"node": node_payload},
        })

        # 2. Link to previous cell if exists
        if prev_cell_id:
            # Deterministic edge ID
            edge_id = str(uuid.uuid5(session_ns, f"edge:{prev_cell_id}:{cell.id}"))
            
            edge_payload = {
                "id": edge_id,
                "type": "semantic",
                "from": prev_cell_id,
                "to": cell.id,
                "role": "next",
            }

            # Deterministic event ID for edge creation
            edge_event_id = str(uuid.uuid5(session_ns, f"event:edge_created:{prev_cell_id}:{cell.id}"))

            events.append({
                "id": edge_event_id,
                "ts": _now_iso(),
                "type": "edge_created",
                "actor": "notebook_bridge",
                "context": session.id,
                "payload": {"edge": edge_payload},
            })

        prev_cell_id = cell.id

    return events
