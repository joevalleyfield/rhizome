"""Thin wrapper module for cell_* reducer handling."""

from __future__ import annotations

from rhizome.graph import BackboneGraph, EventLogEntry, _apply_cell_event


def apply_cell_event(graph: BackboneGraph, event: EventLogEntry) -> None:
    """Delegate to core cell event handler."""

    _apply_cell_event(graph, event)
