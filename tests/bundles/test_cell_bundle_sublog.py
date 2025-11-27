from __future__ import annotations

from pathlib import Path
from typing import Dict, List

from rhizome.bundles import bundle_from_graph, bundle_to_event_sublog
from rhizome.event_log import EventLogEntry, append_events, replay_events
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.view import view_graph_dot


def _cell_event(event_id: str, ts: str, etype: str, payload: Dict[str, object]) -> Dict[str, object]:
    return {
        "id": event_id,
        "ts": ts,
        "type": etype,
        "actor": "tester",
        "context": "nb-bundle",
        "prev": None,
        "hash": "",
        "payload": payload,
    }


def _cell_payload(cell_id: str, notebook_id: str, source: str, metadata: Dict[str, object], outputs: List[Dict[str, object]] | None = None) -> Dict[str, object]:
    cell: Dict[str, object] = {
        "id": f"cell:{notebook_id}/{cell_id}",
        "notebook_id": notebook_id,
        "cell_id": cell_id,
        "cell_type": "code",
        "language": "python",
        "source": source,
        "metadata": metadata,
    }
    if outputs is not None:
        cell["outputs"] = outputs
    return {"cell": cell}


def test_bundle_sublog_includes_cell_events(tmp_path: Path) -> None:
    """bundle_to_event_sublog should filter cell_* events by node membership."""

    log_path = tmp_path / "cell-log.jsonl"
    events = [
        _cell_event("c-create", "2024-01-01T00:00:00Z", "cell_created", _cell_payload("c1", "nb-bundle", "a=1", {"order": {"position": 0}, "tags": ["notebook:nb-bundle"]})),
        _cell_event("c-exec", "2024-01-01T00:00:01Z", "cell_executed", _cell_payload("c1", "nb-bundle", "a=1", {"order": {"position": 0}}, outputs=[{"type": "stream", "text": "ok"}])),
        _cell_event("c-delete", "2024-01-01T00:00:02Z", "cell_deleted", {"id": "cell:nb-bundle/cX"}),
    ]
    append_events(log_path, events)

    full_graph = reduce_events(BackboneGraph(), replay_events(log_path))
    bundle = bundle_from_graph(full_graph, lambda n: "notebook:nb-bundle" in n.meta.tags, bundle_id="bundle-nb")

    sublog = bundle_to_event_sublog(bundle, log_path)
    # Should include create/exec for c1 but not unrelated delete.
    assert [e.type for e in sublog] == ["cell_created", "cell_executed"]
    assert sublog[0].prev is None
    assert sublog[1].prev == sublog[0].hash

    sub_graph = reduce_events(BackboneGraph(), sublog)
    assert set(sub_graph.nodes.keys()) == {"cell:nb-bundle/c1"}
    dot = view_graph_dot(sub_graph)
    assert "cell:nb-bundle/c1" in dot
    assert "box" in dot
