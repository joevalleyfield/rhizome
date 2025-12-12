import asyncio
import json
from pathlib import Path

import pytest
from textual.widgets import Static

from rhizome_tui.app import RhizomeTuiApp
from rhizome_tui.projection import ProjectionRegistry, projection_registry, TreeEntry, TreeModel
from rhizome_tui.substrate import FilterDefinition, FilterState, SnapshotSource
from rhizome.tools.chunker import Chunk, ChunkReason


def _fixture_log_path() -> Path:
    return Path("tests/viewer/annotations/events.jsonl")


def test_projection_cycle_updates_status_label() -> None:
    app = RhizomeTuiApp(_fixture_log_path())

    async def interact() -> None:
        async with app.run_test() as pilot:
            status = app.query_one("#status", Static)
            assert "projection: Identity" in str(status.content)
            await pilot.press("p")
            assert "projection: Node list" in str(status.content)
            await pilot.press("p")
            assert "projection: Conversation" in str(status.content)
            await pilot.press("p")
            assert "projection: Notebook" in str(status.content)

    asyncio.run(interact())


def test_select_entry_allows_empty_tree(tmp_path) -> None:
    log_path = tmp_path / "empty_events.jsonl"
    log_path.write_text("")
    app = RhizomeTuiApp(log_path)

    async def interact() -> None:
        async with app.run_test() as pilot:
            await pilot.pause(0.1)

    asyncio.run(interact())


def test_help_overlay_toggles() -> None:
    app = RhizomeTuiApp(_fixture_log_path())

    async def interact() -> None:
        async with app.run_test() as pilot:
            help_widget = app.query_one("#help-overlay", Static)
            assert help_widget.has_class("hidden")
            await pilot.press("?")
            assert not help_widget.has_class("hidden")
            text = str(help_widget.content)
            assert "Keybindings:" in text
            assert "Navigation:" in text
            assert "Filters:" in text
            assert "Overlays & exit:" in text
            await pilot.press("escape")
            assert help_widget.has_class("hidden")
            assert app.focused is app.tree_widget

    asyncio.run(interact())


def test_snapshot_source_status_line(tmp_path) -> None:
    snapshot = tmp_path / "task-graph.json"
    payload = {
        "schema_version": "task_graph:v0",
        "nodes": [
            {
                "id": "template:a",
                "type": "definition",
                "name": "A template",
                "semantic": {"edges": [], "inputs": [], "outputs": []},
                "body": {"format": "markdown", "content": "body"},
                "meta": {"tags": ["template"]},
            }
        ],
        "edges": [],
    }
    snapshot.write_text(json.dumps(payload), encoding="utf-8")
    app = RhizomeTuiApp(snapshot_path=snapshot)
    app.frame = app.graph_source.load()
    status = app._build_status_line()
    assert f"source: {snapshot}" in status
    assert "events: 0" in status
    assert app.frame.error is None


def test_detail_updates_with_cursor(tmp_path) -> None:
    # Use the real graph artifact so we have multiple nodes to walk.
    app = RhizomeTuiApp(snapshot_path=Path("artifacts/task-graph.json"))

    async def interact() -> None:
        async with app.run_test() as pilot:
            await pilot.pause(0.1)
            for _ in range(4):
                await pilot.press("down")
                await pilot.pause(0.05)
                node = app.tree_widget.cursor_node
                entry = getattr(node, "data", None)
                if not isinstance(entry, TreeEntry) or not entry.node_id:
                    continue
                rendered = projection_registry.get(None).render_detail(entry.node_id, app.frame.graph)
                expected = rendered.render_text() if hasattr(rendered, "render_text") else rendered
                assert app.detail_widget.text == expected

    asyncio.run(interact())


def test_filter_toggle_rebuilds_tree(tmp_path) -> None:
    snapshot = tmp_path / "graph.json"
    payload = {
        "schema_version": "backbone:v0",
        "nodes": [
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
        "edges": [],
    }
    snapshot.write_text(json.dumps(payload), encoding="utf-8")
    app = RhizomeTuiApp(snapshot_path=snapshot)

    async def interact() -> None:
        async with app.run_test() as pilot:
            await pilot.pause(0.1)
            assert len(app.tree_model.roots) >= 1
            await pilot.press("1")  # hide definitions
            await pilot.pause(0.1)
            # After hiding definitions, only annotation should remain.
            node_labels = [node.data.label for node in app.tree_widget.root.children if getattr(node, "data", None)]
            assert any("annotation" in label.lower() or "Note" in label for label in node_labels)

    asyncio.run(interact())


def test_filter_overlay_toggles(tmp_path) -> None:
    snapshot = tmp_path / "graph.json"
    payload = {
        "schema_version": "backbone:v0",
        "nodes": [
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
        "edges": [],
    }
    snapshot.write_text(json.dumps(payload), encoding="utf-8")
    app = RhizomeTuiApp(snapshot_path=snapshot)

    async def interact() -> None:
        async with app.run_test() as pilot:
            await pilot.pause(0.1)
            overlay = app.query_one("#filter-overlay", Static)
            assert overlay.has_class("hidden")
            await pilot.press("f")
            assert not overlay.has_class("hidden")
            assert "Filters (press 1-9" in str(overlay.content)
            assert "Hide definitions" in str(overlay.content)
            await pilot.press("1")
            await pilot.pause(0.05)
            assert "[x]" in str(overlay.content)
            await pilot.press("f")
            assert overlay.has_class("hidden")

    asyncio.run(interact())


def test_filter_hotkeys_extend_beyond_three(tmp_path) -> None:
    snapshot = tmp_path / "graph.json"
    payload = {
        "schema_version": "backbone:v0",
        "nodes": [
            {
                "id": "def:a",
                "type": "definition",
                "name": "A",
                "semantic": {"edges": [], "inputs": [], "outputs": []},
                "body": {"format": "markdown", "content": "A"},
                "meta": {"tags": ["template"]},
            }
        ],
        "edges": [],
    }
    snapshot.write_text(json.dumps(payload), encoding="utf-8")

    class FilterHeavyProjection:
        name = "filter-heavy"
        label = "Filter-heavy"
        group = "Tests"

        def render_tree(self, graph):
            return TreeModel(roots=[TreeEntry(entry_id="node:def:a", label="A", node_id="def:a")])

        def render_detail(self, node_id, graph):
            return f"detail for {node_id}"

        def filters(self, graph):
            return FilterState(
                [
                    FilterDefinition(
                        f"f{i}",
                        f"Filter {i}",
                        predicate=lambda node, i=i: True,
                        mode="exclude",
                        group="Primary" if i < 3 else "Secondary",
                    )
                    for i in range(1, 5)
                ]
            )

    registry = ProjectionRegistry([FilterHeavyProjection])
    app = RhizomeTuiApp(snapshot_path=snapshot, projection_registry_override=registry)

    async def interact() -> None:
        async with app.run_test() as pilot:
            await pilot.pause(0.1)
            overlay = app.query_one("#filter-overlay", Static)
            await pilot.press("f")
            assert "Filter 4" in str(overlay.content)
            assert "[Primary]" in str(overlay.content)
            assert "[Secondary]" in str(overlay.content)
            await pilot.press("4")
            await pilot.pause(0.05)
            assert "[x]" in str(overlay.content)

    asyncio.run(interact())


def test_bundle_path_limits_graph() -> None:
    log_path = _fixture_log_path()
    bundle_path = Path("tests/viewer/annotations/bundle.yaml")
    app = RhizomeTuiApp(log_path=log_path, bundle_path=bundle_path)

    async def interact() -> None:
        async with app.run_test() as pilot:
            await pilot.pause(0.1)
            ids = _gather_entry_ids(app.tree_model.roots)
            assert ids == {"target-alpha", "ann-alpha-0"}
            assert "bundle:" in app._source_label()

    asyncio.run(interact())


def test_edit_overlay_calls_submit(monkeypatch, tmp_path) -> None:
    """Edit overlay should surface inputs to submit_edit and capture snapshot/errors."""

    log_path = tmp_path / "events.jsonl"
    log_path.write_text("", encoding="utf-8")
    app = RhizomeTuiApp(log_path=log_path)
    calls: dict[str, dict] = {}

    def fake_submit_edit(**kwargs):
        calls["kwargs"] = kwargs
        return {"status": "ok", "snapshot_id": "snap-123"}

    monkeypatch.setattr("rhizome_tui.app.submit_edit", fake_submit_edit)

    async def interact() -> None:
        async with app.run_test() as pilot:
            await pilot.pause(0.05)
            app.frame.graph.chunks_by_doc = {
                ("sample.md", "markdown"): [
                    Chunk(
                        chunk_id="chunk-1",
                        start=0,
                        end=5,
                        text="hello",
                        semantic_role={"kind": "section", "scope": "markdown"},
                        reasons=[
                            ChunkReason(
                                reason_kind="symbol",
                                source="lsp",
                                rule_id="Section",
                                label=None,
                                start=0,
                                end=5,
                            )
                        ],
                    )
                ]
            }
            await pilot.press("e")
            overlay = app.query_one("#edit-overlay", Static)
            assert not overlay.has_class("hidden")
            app.edit_text_input.value = "updated text"
            app.edit_role_input.value = "callout"
            app.action_apply_edit()

            assert calls["kwargs"]["text"] == "updated text"
            assert calls["kwargs"]["semantic_role"]["kind"] == "callout"
            assert app.frame.snapshot_id == "snap-123"
            assert app.frame.error is None

    asyncio.run(interact())


def test_edit_overlay_honors_global_keys(monkeypatch, tmp_path) -> None:
    """x/X/escape should work even while inputs are focused."""

    log_path = tmp_path / "events.jsonl"
    log_path.write_text("", encoding="utf-8")
    app = RhizomeTuiApp(log_path=log_path)
    calls: list[dict] = []

    def fake_submit_edit(**kwargs):
        calls.append(kwargs)
        return {"status": "ok", "snapshot_id": "snap-abc"}

    monkeypatch.setattr("rhizome_tui.app.submit_edit", fake_submit_edit)

    async def interact() -> None:
        async with app.run_test() as pilot:
            await pilot.pause(0.05)
            app.frame.graph.chunks_by_doc = {
                ("sample.md", "markdown"): [
                    Chunk(
                        chunk_id="chunk-1",
                        start=0,
                        end=5,
                        text="hello",
                        semantic_role={"kind": "section", "scope": "markdown"},
                        reasons=[
                            ChunkReason(
                                reason_kind="symbol",
                                source="lsp",
                                rule_id="Section",
                                label=None,
                                start=0,
                                end=5,
                            )
                        ],
                    )
                ]
            }
            await pilot.press("e")
            overlay = app.query_one("#edit-overlay", Static)
            assert not overlay.has_class("hidden")
            # Inputs are focused; x should still trigger submit.
            await pilot.press("x")
            await pilot.pause(0.05)
            assert calls, "submit_edit not invoked"
            assert app.frame.snapshot_id == "snap-abc"
            # Escape should close overlay.
            await pilot.press("escape")
            assert overlay.has_class("hidden")

    asyncio.run(interact())


def _gather_entry_ids(entries: list[TreeEntry]) -> set[str]:
    ids: set[str] = set()
    for entry in entries:
        if entry.node_id:
            ids.add(entry.node_id)
        ids.update(_gather_entry_ids(entry.children))
    return ids
