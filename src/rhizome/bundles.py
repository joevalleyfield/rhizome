"""Bundle utilities for grouping nodes, edges, and events."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Optional

import yaml

from rhizome.event_log import EventDict, EventLogEntry, compute_hash, replay_events
from rhizome.graph import BackboneGraph
from rhizome.identity import random_uuid
from rhizome.nodes import Node


@dataclass
class Bundle:
    id: str
    name: Optional[str]
    nodes: List[str]
    edges: List[str]
    events: List[str] = field(default_factory=list)
    metadata: Dict[str, object] = field(default_factory=dict)


def load_bundle(path: Path) -> Bundle:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("bundle file must be a mapping")

    bundle_id = raw.get("id") or random_uuid()
    name = raw.get("name")
    nodes = _expect_list_of_strings(raw.get("nodes", []), "nodes")
    edges = _expect_list_of_strings(raw.get("edges", []), "edges")
    events = _expect_list_of_strings(raw.get("events", []), "events")
    metadata = raw.get("metadata", {})
    if metadata is None:
        metadata = {}
    if not isinstance(metadata, dict):
        raise ValueError("metadata must be a mapping")

    return Bundle(
        id=str(bundle_id),
        name=str(name) if isinstance(name, str) else None,
        nodes=nodes,
        edges=edges,
        events=events,
        metadata=metadata,
    )


def bundle_from_graph(graph: BackboneGraph, selector: Callable[[Node], bool], bundle_id: Optional[str] = None) -> Bundle:
    selected_nodes = [node_id for node_id, node in graph.nodes.items() if selector(node)]
    selected_set = set(selected_nodes)
    selected_edges = [
        edge_id for edge_id, edge in graph.edges.items() if edge.from_id in selected_set and edge.to_id in selected_set
    ]
    return Bundle(
        id=bundle_id or random_uuid(),
        name=None,
        nodes=selected_nodes,
        edges=selected_edges,
        events=[],
        metadata={},
    )


def bundle_to_event_sublog(bundle: Bundle, log_path: Path) -> List[EventLogEntry]:
    """Return a hash-consistent sublog containing bundle-related events."""
    target_nodes = set(bundle.nodes)
    target_edges = set(bundle.edges)
    target_events = set(bundle.events)

    filtered: List[EventLogEntry] = []
    prev_hash: Optional[str] = None

    for event in replay_events(log_path):
        if not _event_matches_bundle(event, target_nodes, target_edges, target_events):
            continue
        raw: EventDict = event.to_dict()
        raw["prev"] = prev_hash
        raw["hash"] = ""
        entry = EventLogEntry.from_dict(raw)
        entry.hash = compute_hash(entry)
        prev_hash = entry.hash
        filtered.append(entry)

    return filtered


# Helpers


def _expect_list_of_strings(value: object, context: str) -> List[str]:
    if value is None:
        return []
    if not isinstance(value, list):
        raise ValueError(f"{context} must be a list")
    out: List[str] = []
    for item in value:
        if not isinstance(item, str):
            raise ValueError(f"{context} entries must be strings")
        out.append(item)
    return out


def _event_matches_bundle(event: EventLogEntry, nodes: set[str], edges: set[str], events: set[str]) -> bool:
    if events and event.id in events:
        return True

    etype = event.type
    payload = event.payload
    if etype in {"node_created", "node_deleted"}:
        node_payload = payload.get("node") if etype == "node_created" else payload
        node_id = node_payload.get("id") if isinstance(node_payload, dict) else None
        return isinstance(node_id, str) and node_id in nodes
    if etype == "node_updated":
        prior_id = payload.get("prior_id")
        return isinstance(prior_id, str) and prior_id in nodes
    if etype in {"cell_created", "cell_updated", "cell_executed"}:
        cell_obj = payload.get("cell") if isinstance(payload.get("cell"), dict) else None
        cell_id = cell_obj.get("id") if isinstance(cell_obj, dict) else None
        return isinstance(cell_id, str) and cell_id in nodes
    if etype == "cell_deleted":
        cell_id = payload.get("id")
        return isinstance(cell_id, str) and cell_id in nodes
    if etype in {"edge_created", "edge_deleted"}:
        edge_payload = payload.get("edge") if etype == "edge_created" else payload
        edge_id = edge_payload.get("id") if isinstance(edge_payload, dict) else None
        if isinstance(edge_id, str) and edge_id in edges:
            return True
        if etype == "edge_created" and isinstance(edge_payload, dict):
            from_id = edge_payload.get("from")
            to_id = edge_payload.get("to")
            return (
                isinstance(from_id, str)
                and isinstance(to_id, str)
                and from_id in nodes
                and to_id in nodes
            )
    return False
