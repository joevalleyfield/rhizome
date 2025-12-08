import json
from typing import Iterable
from pathlib import Path

import pytest

from rhizome.event_log import replay_events
from rhizome.event_log import EventLogEntry
from rhizome_tui.substrate import (
    BundleSource,
    DetailDocument,
    DetailField,
    DetailSection,
    FilterDefinition,
    FilterState,
    FocusState,
    LogSource,
    NavigationState,
    ReducerSource,
    SnapshotSource,
    stable_node_sort,
)


def _write_snapshot(path: Path, nodes: list[dict], edges: list[dict] | None = None) -> None:
    payload = {"schema_version": "backbone:v0", "nodes": nodes, "edges": edges or []}
    path.write_text(json.dumps(payload), encoding="utf-8")


def test_snapshot_source_loads_graph(tmp_path: Path) -> None:
    snapshot = tmp_path / "graph.json"
    _write_snapshot(
        snapshot,
        [
            {
                "id": "template:a",
                "type": "definition",
                "name": "A",
                "semantic": {"edges": [], "inputs": [], "outputs": []},
                "body": {"format": "markdown", "content": "A"},
                "meta": {"tags": ["template"]},
            }
        ],
    )

    source = SnapshotSource(snapshot)
    frame = source.load()

    assert frame.mode == "static"
    assert frame.error is None
    assert frame.event_count == 0
    assert "template:a" in frame.graph.nodes
    assert frame.last_event is None
    assert frame.source_label.endswith("graph.json")


def test_snapshot_source_reports_missing_file(tmp_path: Path) -> None:
    missing = tmp_path / "missing.json"
    frame = SnapshotSource(missing).load()
    assert frame.graph.nodes == {}
    assert frame.error and "missing" in frame.error


def test_bundle_source_filters_graph(tmp_path: Path) -> None:
    snapshot = tmp_path / "graph.json"
    _write_snapshot(
        snapshot,
        [
            {
                "id": "def:a",
                "type": "definition",
                "name": "A",
                "semantic": {"edges": [], "inputs": [], "outputs": []},
                "body": {"format": "markdown", "content": "A"},
                "meta": {"tags": ["template"]},
            },
            {
                "id": "def:b",
                "type": "definition",
                "name": "B",
                "semantic": {"edges": [], "inputs": [], "outputs": []},
                "body": {"format": "markdown", "content": "B"},
                "meta": {"tags": ["template"]},
            },
        ],
        edges=[
            {
                "id": "edge-ab",
                "from": "def:a",
                "to": "def:b",
                "label": "enables",
                "meta": {},
            }
        ],
    )
    bundle = tmp_path / "bundle.yaml"
    bundle.write_text(
        "\n".join(
            [
                "id: test-bundle",
                "nodes:",
                "  - def:a",
                "edges:",
                "  - edge-ab",
                "events: []",
            ]
        ),
        encoding="utf-8",
    )

    source = BundleSource(bundle, SnapshotSource(snapshot))
    frame = source.load()

    assert frame.error is None
    assert frame.mode == "static"
    assert set(frame.graph.nodes) == {"def:a"}
    # Edge is dropped because it references a missing node.
    assert not frame.graph.edges
    assert frame.source_label.startswith("bundle:")


def test_bundle_source_reports_missing_bundle(tmp_path: Path) -> None:
    snapshot = tmp_path / "graph.json"
    _write_snapshot(
        snapshot,
        [
            {
                "id": "def:a",
                "type": "definition",
                "name": "A",
                "semantic": {"edges": [], "inputs": [], "outputs": []},
                "body": {"format": "markdown", "content": "A"},
                "meta": {"tags": ["template"]},
            }
        ],
    )
    source = BundleSource(tmp_path / "missing.yaml", SnapshotSource(snapshot))
    frame = source.load()
    assert frame.graph.nodes == {}
    assert frame.error and "bundle" in frame.error.lower()


def test_reducer_source_builds_graph_from_provider() -> None:
    provider_calls = 0

    def _provider() -> Iterable[EventLogEntry]:
        nonlocal provider_calls
        provider_calls += 1
        return replay_events(Path("tests/viewer/annotations/events.jsonl"))

    source = ReducerSource(_provider, label_text="live-bus")
    frame = source.load()
    assert frame.mode == "live"
    assert frame.error is None
    assert frame.event_count > 0
    assert frame.last_event is not None
    assert provider_calls == 1
    assert "target-alpha" in frame.graph.nodes
    assert "live-bus" in frame.source_label
    assert source.mtime() is not None


def test_reducer_source_respects_backoff_on_failure() -> None:
    times = [0.0, 0.5, 1.5, 2.5]
    time_iter = iter(times)
    provider_calls = 0

    def _time():
        return next(time_iter)

    def _provider() -> Iterable[EventLogEntry]:
        nonlocal provider_calls
        provider_calls += 1
        if provider_calls == 1:
            raise RuntimeError("boom")
        return []

    source = ReducerSource(_provider, label_text="live-bus", backoff_seconds=1.0, time_fn=_time)

    frame1 = source.load()
    assert frame1.error and "boom" in frame1.error
    assert provider_calls == 1

    # Next call before backoff expires should not hit provider.
    frame2 = source.load()
    assert provider_calls == 1
    assert frame2.error == frame1.error

    # After backoff, provider called again.
    frame3 = source.load()
    assert provider_calls == 2
    assert frame3.error is None


def test_log_source_replays_event_log() -> None:
    log_path = Path("tests/viewer/annotations/events.jsonl")
    source = LogSource(log_path)

    frame = source.load()

    assert frame.mode == "live"
    assert frame.error is None
    assert frame.event_count > 0
    assert frame.last_event is not None
    assert "target-alpha" in frame.graph.nodes


def test_navigation_state_orders_ids() -> None:
    state = NavigationState(["c", "a", "b"])
    assert state.cursor_id == "a"

    state.move(1)
    assert state.cursor_id == "b"

    state.move(5)
    assert state.cursor_id == "c"

    state.move(-2)
    assert state.cursor_id == "a"


def test_navigation_state_respects_initial_cursor() -> None:
    state = NavigationState(["c", "a", "b"], cursor_id="c")
    assert state.cursor_id == "c"
    state.move(1)
    assert state.cursor_id == "c"


def test_filter_state_applies_predicates(tmp_path: Path) -> None:
    snapshot = tmp_path / "graph.json"
    _write_snapshot(
        snapshot,
        [
            {
                "id": "def:a",
                "type": "definition",
                "name": "A",
                "semantic": {"edges": [], "inputs": [], "outputs": []},
                "body": {"format": "markdown", "content": "A"},
                "meta": {"tags": ["template"]},
            },
            {
                "id": "ann:a",
                "type": "annotation",
                "name": "Note",
                "semantic": {"edges": [], "inputs": [], "outputs": []},
                "body": {"format": "markdown", "content": "note"},
                "meta": {"tags": ["annotation"]},
            },
        ],
    )
    graph = SnapshotSource(snapshot).load().graph

    filters = FilterState(
        [
            FilterDefinition("definitions", "Definitions", lambda node: node.type == "definition", mode="exclude"),
            FilterDefinition("annotations", "Annotations", lambda node: node.type == "annotation", mode="exclude"),
        ]
    )

    # Default state keeps everything.
    assert {n.id for n in filters.apply(graph)} == {"def:a", "ann:a"}

    filters.toggle("definitions")  # hide definitions
    assert {n.id for n in filters.apply(graph)} == {"ann:a"}

    filters.toggle("annotations")  # hide annotations too
    assert {n.id for n in filters.apply(graph)} == set()

    filters.toggle("definitions")  # show definitions again, annotations still hidden
    assert {n.id for n in filters.apply(graph)} == {"def:a"}


def test_filter_state_labels_and_modes(tmp_path: Path) -> None:
    snapshot = tmp_path / "graph.json"
    _write_snapshot(
        snapshot,
        [
            {
                "id": "def:a",
                "type": "definition",
                "name": "A",
                "semantic": {"edges": [], "inputs": [], "outputs": []},
                "body": {"format": "markdown", "content": "A"},
                "meta": {"tags": ["template"]},
            },
            {
                "id": "inst:a",
                "type": "instance",
                "name": "A inst",
                "semantic": {"edges": [], "inputs": [], "outputs": []},
                "body": {"format": "markdown", "content": "inst"},
                "meta": {"tags": []},
            },
        ],
    )
    graph = SnapshotSource(snapshot).load().graph
    filters = FilterState(
        [
            FilterDefinition(
                "only-definitions",
                "Only definitions",
                lambda node: node.type == "definition",
                mode="include",
                default_active=False,
            )
        ]
    )

    assert filters.descriptors() == [
        {"name": "only-definitions", "label": "Only definitions", "mode": "include", "active": False, "group": None}
    ]
    assert {n.id for n in filters.apply(graph)} == {"def:a", "inst:a"}

    filters.toggle("only-definitions")
    assert filters.active_filters == ["only-definitions"]
    assert {n.id for n in filters.apply(graph)} == {"def:a"}


def test_focus_state_tracks_targets() -> None:
    focus = FocusState(["tree", "detail", "filters"], current="detail")
    assert focus.current == "detail"
    assert focus.targets() == ["tree", "detail", "filters"]
    focus.focus("filters")
    assert focus.current == "filters"
    focus.cycle()
    assert focus.current == "tree"
    focus.cycle(-1)
    assert focus.current == "filters"


def test_detail_document_renders_sections() -> None:
    doc = DetailDocument(
        header="node-a [definition]",
        sections=[
            DetailSection(
                title="identity",
                fields=[DetailField("id", "node-a"), DetailField("name", "Node A")],
            ),
            DetailSection(
                title="summary",
                body="Line one\nLine two",
            ),
        ],
    )
    text = doc.render_text()
    assert "node-a [definition]" in text.splitlines()[0]
    assert "- id: node-a" in text
    assert "summary:" in text
    assert "Line two" in text


def test_stable_node_sort_orders_by_name_then_id(tmp_path: Path) -> None:
    snapshot = tmp_path / "graph.json"
    _write_snapshot(
        snapshot,
        [
            {
                "id": "def:b",
                "type": "definition",
                "name": "Beta",
                "semantic": {"edges": [], "inputs": [], "outputs": []},
                "body": {"format": "markdown", "content": "B"},
                "meta": {"tags": []},
            },
            {
                "id": "def:a",
                "type": "definition",
                "name": "Alpha",
                "semantic": {"edges": [], "inputs": [], "outputs": []},
                "body": {"format": "markdown", "content": "A"},
                "meta": {"tags": []},
            },
            {
                "id": "def:a-2",
                "type": "definition",
                "name": "Alpha",
                "semantic": {"edges": [], "inputs": [], "outputs": []},
                "body": {"format": "markdown", "content": "A2"},
                "meta": {"tags": []},
            },
        ],
    )
    graph = SnapshotSource(snapshot).load().graph
    ordered = stable_node_sort(graph.nodes.values())
    assert [node.id for node in ordered] == ["def:a", "def:a-2", "def:b"]
