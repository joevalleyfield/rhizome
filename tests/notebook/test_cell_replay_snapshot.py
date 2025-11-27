from __future__ import annotations

"""Notebook cell event replay and snapshot parity tests."""

from pathlib import Path
from typing import Dict, List

import pytest

from rhizome.bundles import bundle_from_graph
from rhizome.event_log import EventLogEntry
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.snapshot import load_snapshot, save_snapshot
from rhizome.view import graph_to_dict, graph_to_json, view_graph


def _event(event_id: str, ts: str, etype: str, payload: Dict[str, object]) -> EventLogEntry:
    """Build a minimally valid event for reducer tests."""

    return EventLogEntry.from_dict(
        {
            "id": event_id,
            "ts": ts,
            "type": etype,
            "actor": "tester",
            "context": "nb-1",
            "prev": None,
            "hash": "",
            "payload": payload,
        }
    )


def _cell_payload(
    cell_id: str,
    notebook_id: str,
    cell_type: str,
    language: str,
    source: str,
    metadata: Dict[str, object],
    outputs: List[Dict[str, object]] | None = None,
) -> Dict[str, object]:
    """Canonical cell payload used across tests."""

    cell: Dict[str, object] = {
        "id": f"cell:{notebook_id}/{cell_id}",
        "notebook_id": notebook_id,
        "cell_id": cell_id,
        "cell_type": cell_type,
        "language": language,
        "source": source,
        "metadata": metadata,
    }
    if outputs is not None:
        cell["outputs"] = outputs
    return {"cell": cell}


def test_cell_created_snapshot_parity(tmp_path: Path) -> None:
    """cell_created should round-trip through snapshot with viewer parity."""

    events = [
        _event(
            "e-cell-create",
            "2024-01-01T00:00:00Z",
            "cell_created",
            _cell_payload(
                cell_id="c1",
                notebook_id="nb-1",
                cell_type="code",
                language="python",
                source="print('hi')",
                    metadata={"order": {"position": 0}, "tags": ["intro"]},
            ),
        )
    ]
    graph = reduce_events(BackboneGraph(), events)

    snapshot_path = tmp_path / "snapshot.json"
    save_snapshot(graph, snapshot_path)
    loaded = load_snapshot(snapshot_path)

    assert graph_to_dict(graph) == graph_to_dict(loaded)

    # Text view should expose the cell id and language/source summary.
    text_view = view_graph(graph)
    assert "cell:nb-1/c1" in text_view
    assert "language=python" in text_view
    assert "print('hi')" in text_view

    # JSON view should be deterministic for replay vs snapshot.
    assert graph_to_json(graph) == graph_to_json(loaded)


def test_cell_update_overwrites_source(tmp_path: Path) -> None:
    """cell_updated replaces cell contents while keeping deterministic state."""

    events = [
        _event(
            "e-cell-create",
            "2024-01-01T00:00:00Z",
            "cell_created",
            _cell_payload(
                cell_id="c1",
                notebook_id="nb-1",
                cell_type="code",
                language="python",
                source="print('hi')",
                    metadata={"order": {"position": 0}},
            ),
        ),
        _event(
            "e-cell-update",
            "2024-01-01T00:00:01Z",
            "cell_updated",
            {
                "prior_id": "cell:nb-1/c1",
                **_cell_payload(
                    cell_id="c1",
                    notebook_id="nb-1",
                    cell_type="code",
                    language="python",
                    source="print('bye')",
                    metadata={"order": {"position": 0}, "execution_count": 2},
                ),
            },
        ),
    ]
    graph = reduce_events(BackboneGraph(), events)
    node = graph.nodes["cell:nb-1/c1"]
    assert "print('bye')" in str(node.body.content)
    assert node.meta.order == {"position": 0}
    assert "execution_count" in str(node.body.content)

    snapshot_path = tmp_path / "snap-update.json"
    save_snapshot(graph, snapshot_path)
    loaded = load_snapshot(snapshot_path)
    assert graph_to_dict(graph) == graph_to_dict(loaded)


def test_cell_execution_appends_outputs(tmp_path: Path) -> None:
    """cell_executed appends outputs in order."""

    outputs = [
        {"type": "stream", "text": "hello\n"},
        {"type": "execute_result", "data": {"text/plain": "42"}, "execution_count": 1},
    ]
    events = [
        _event(
            "e-cell-create",
            "2024-01-01T00:00:00Z",
            "cell_created",
            _cell_payload(
                cell_id="c1",
                notebook_id="nb-1",
                cell_type="code",
                language="python",
                source="x = 1",
                    metadata={"order": {"position": 0}},
            ),
        ),
        _event(
            "e-cell-exec",
            "2024-01-01T00:00:02Z",
            "cell_executed",
            _cell_payload(
                cell_id="c1",
                notebook_id="nb-1",
                cell_type="code",
                language="python",
                source="x = 1",
                    metadata={"order": {"position": 0}, "execution_count": 1},
                outputs=outputs,
            ),
        ),
    ]
    graph = reduce_events(BackboneGraph(), events)
    node = graph.nodes["cell:nb-1/c1"]

    content_repr = str(node.body.content)
    assert "execute_result" in content_repr
    assert "hello" in content_repr

    snapshot_path = tmp_path / "snap-exec.json"
    save_snapshot(graph, snapshot_path)
    loaded = load_snapshot(snapshot_path)
    assert graph_to_dict(graph) == graph_to_dict(loaded)


def test_multiple_executions_preserve_history() -> None:
    """Multiple cell_executed events should append to execution history."""

    outputs1 = [{"type": "stream", "text": "first\n"}]
    outputs2 = [{"type": "stream", "text": "second\n"}]
    events = [
        _event(
            "e-cell-create",
            "2024-01-01T00:00:00Z",
            "cell_created",
            _cell_payload(
                cell_id="c2",
                notebook_id="nb-1",
                cell_type="code",
                language="python",
                source="y = 1",
                    metadata={"order": {"position": 1}},
            ),
        ),
        _event(
            "e-cell-exec-1",
            "2024-01-01T00:00:01Z",
            "cell_executed",
            _cell_payload(
                cell_id="c2",
                notebook_id="nb-1",
                cell_type="code",
                language="python",
                source="y = 1",
                metadata={"order": {"position": 1}},
                outputs=outputs1,
            ),
        ),
        _event(
            "e-cell-exec-2",
            "2024-01-01T00:00:02Z",
            "cell_executed",
            _cell_payload(
                cell_id="c2",
                notebook_id="nb-1",
                cell_type="code",
                language="python",
                source="y = 1",
                metadata={"order": {"position": 1}},
                outputs=outputs2,
            ),
        ),
    ]

    graph = reduce_events(BackboneGraph(), events)
    node = graph.nodes["cell:nb-1/c2"]
    assert isinstance(node.body.content, dict)
    history = node.body.content.get("execution")
    assert isinstance(history, list)
    assert len(history) == 2
    assert history[0]["outputs"][0]["text"] == "first\n"
    assert history[1]["outputs"][0]["text"] == "second\n"


def test_bundle_includes_cells() -> None:
    """Cells should participate in bundles (e.g., notebook-scoped selection)."""

    events = [
        _event(
            "e-cell-create",
            "2024-01-01T00:00:00Z",
            "cell_created",
            _cell_payload(
                cell_id="c1",
                notebook_id="nb-2",
                cell_type="markdown",
                language="markdown",
                source="# Title",
                    metadata={"order": {"position": 0}, "tags": ["notebook:nb-2"]},
            ),
        )
    ]
    graph = reduce_events(BackboneGraph(), events)

    bundle = bundle_from_graph(graph, lambda n: "notebook:nb-2" in n.meta.tags)
    assert "cell:nb-2/c1" in bundle.nodes

    text_view = view_graph(graph)
    assert "markdown" in text_view
