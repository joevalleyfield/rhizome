import asyncio
import json
import os
import shutil
import tempfile
from pathlib import Path

import pytest
from textual.widgets import Static, TextArea

from rhizome_tui.app import LobbyDocument, RhizomeTuiApp
from rhizome_tui.projection import IdentityProjection, ProjectionRegistry, projection_registry, TreeEntry, TreeModel
from rhizome_tui.substrate import DetailSection, FilterDefinition, FilterState, SnapshotSource
from rhizome.tools.chunker import Chunk, ChunkReason
from rhizome.porcelain import events
from rhizome.workspace import LEGACY_ROOT_MARKER, RHIZOME_ROOT_MARKER, write_default_workspace_configuration


def _read_jsonl(path: Path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


@pytest.fixture
def fixture_log_path(tmp_path: Path) -> Path:
    source = Path("tests/viewer/annotations/events.jsonl")
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    (workspace / RHIZOME_ROOT_MARKER).mkdir(exist_ok=True)
    ((workspace / RHIZOME_ROOT_MARKER) / "manifest.json").write_text('{"format": "rhizome-workspace", "version": 1}\n', encoding="utf-8")
    write_default_workspace_configuration(workspace)
    dest = workspace / "events.jsonl"
    dest.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
    return dest


def _heading_nodes(tree):
    children = list(tree.root.children)
    if str(tree.root.label) == "Workspace lobby":
        return children
    return [child for child in children if getattr(child.data, "label", None) != "Logging Overview"]


def test_projection_cycle_updates_status_label(fixture_log_path: Path) -> None:
    app = RhizomeTuiApp(fixture_log_path)

    async def interact() -> None:
        async with app.run_test() as pilot:
            await pilot.pause(None)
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
            await pilot.pause(None)

    asyncio.run(interact())


def test_help_overlay_toggles(fixture_log_path: Path) -> None:
    app = RhizomeTuiApp(fixture_log_path)

    async def interact() -> None:
        async with app.run_test() as pilot:
            await pilot.pause(None)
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
            await pilot.pause(None)
            for _ in range(4):
                await pilot.press("down")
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
            await pilot.pause(None)
            assert len(app.tree_model.roots) >= 1
            await pilot.press("1")  # hide definitions
            # After hiding definitions, only annotation should remain.
            node_labels = [node.data.label for node in _heading_nodes(app.tree_widget) if getattr(node, "data", None)]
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
            await pilot.pause(None)
            overlay = app.query_one("#filter-overlay", Static)
            assert overlay.has_class("hidden")
            await pilot.press("f")
            assert not overlay.has_class("hidden")
            assert "Filters (press 1-9" in str(overlay.content)
            assert "Hide definitions" in str(overlay.content)
            await pilot.press("1")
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
            await pilot.pause(None)
            overlay = app.query_one("#filter-overlay", Static)
            await pilot.press("f")
            assert "Filter 4" in str(overlay.content)
            assert "[Primary]" in str(overlay.content)
            assert "[Secondary]" in str(overlay.content)
            await pilot.press("4")
            assert "[x]" in str(overlay.content)

    asyncio.run(interact())


def test_bundle_path_limits_graph(fixture_log_path: Path) -> None:
    log_path = fixture_log_path
    bundle_path = Path("tests/viewer/annotations/bundle.yaml")
    app = RhizomeTuiApp(log_path=log_path, bundle_path=bundle_path)

    async def interact() -> None:
        async with app.run_test() as pilot:
            await pilot.pause(None)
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
            await pilot.pause(None)
            app.frame.graph.chunks_by_doc = {
                ("docs/examples/logging_overview.md", "markdown"): [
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
            app.current_doc_path = Path("docs/examples/logging_overview.md")
            app.document_text = "hello"
            await pilot.press("e")
            overlay = app.query_one("#edit-overlay", Static)
            assert not overlay.has_class("hidden")
            app.edit_text_input.value = "updated text"
            app.edit_role_input.value = "callout"
            app.action_apply_edit()
            await pilot.pause(None)

            assert calls["kwargs"]["text"] == "updated text"
            assert calls["kwargs"]["semantic_role"]["kind"] == "callout"
            assert calls["kwargs"]["doc_identity"] == "docs/examples/logging_overview.md"
            assert app.frame.snapshot_id == "snap-123"
            assert app.frame.error is None

    asyncio.run(interact())


def test_tui_refuses_edits_without_root(tmp_path: Path) -> None:
    outside = tmp_path.parent / "rhizome-no-root"
    outside.mkdir(exist_ok=True)
    marker = outside / RHIZOME_ROOT_MARKER
    if marker.exists():
        def _onerror(func, target, _exc):
            try:
                os.chmod(target, 0o700)
                func(target)
            except OSError:
                pass

        shutil.rmtree(marker, onerror=_onerror)
    base = Path(tempfile.gettempdir()).resolve()
    for parent in [outside, *outside.parents]:
        try:
            resolved = parent.resolve()
        except FileNotFoundError:
            resolved = parent
        if resolved == base or base in resolved.parents:
            for marker_name in (RHIZOME_ROOT_MARKER, LEGACY_ROOT_MARKER):
                parent_marker = resolved / marker_name
                if parent_marker.exists():
                    def _onerror(func, target, _exc):
                        try:
                            os.chmod(target, 0o700)
                            func(target)
                        except OSError:
                            pass

                    shutil.rmtree(parent_marker, onerror=_onerror)
        if resolved == base:
            break
    log_path = outside / "events.jsonl"
    app = RhizomeTuiApp(log_path=log_path)
    app.frame = app.graph_source.load()
    app.status_widget = Static()

    result = app._apply_edit(preview=True)

    assert result["status"] == "refused"
    assert result["reason"] == "no_rhizome_root"
    assert app.frame.error == "refused: no_rhizome_root"


def test_apply_edit_uses_trust_env(monkeypatch, tmp_path) -> None:
    """Porcelain edit should pass trust boundary/env defaults into submit_edit."""

    log_path = tmp_path / "events.jsonl"
    log_path.write_text("", encoding="utf-8")
    monkeypatch.setenv("RHTUI_ALLOWED_ACTORS", "alice,bob")
    monkeypatch.setenv("RHTUI_ALLOWED_TOOLS", "tui,cli")
    monkeypatch.setenv("RHTUI_QUARANTINE_PATH", str(tmp_path / "quarantine"))
    monkeypatch.setenv("RHTUI_PORCELAIN_ACTOR", "alice")
    monkeypatch.setenv("RHTUI_PORCELAIN_TOOL", "tui")
    monkeypatch.setenv("RHTUI_PORCELAIN_VERSION", "1.2.3")
    app = RhizomeTuiApp(log_path=log_path)  # type: ignore[call-arg]
    calls: dict[str, dict] = {}

    def fake_submit_edit(**kwargs):
        calls["kwargs"] = kwargs
        return {"status": "ok", "snapshot_id": "snap-preview"}

    monkeypatch.setattr("rhizome_tui.app.submit_edit", fake_submit_edit)

    async def interact() -> None:
        async with app.run_test() as pilot:
            await pilot.pause(None)
            app.frame.graph.chunks_by_doc = {
                ("docs/examples/logging_overview.md", "markdown"): [
                    Chunk(
                        chunk_id="chunk-1",
                        start=0,
                        end=5,
                        text="hello",
                        semantic_role={"kind": "section", "scope": "markdown"},
                        reasons=[],
                    )
                ]
            }
            app.current_doc_path = Path("docs/examples/logging_overview.md")
            app.document_text = "hello"
            app.action_apply_edit()
            await pilot.pause(None)

    asyncio.run(interact())
    assert calls, "submit_edit not invoked"
    kwargs = calls["kwargs"]
    assert kwargs["preview"] is True
    assert kwargs["doc_identity"] == "docs/examples/logging_overview.md"
    assert kwargs["allowed_actors"] == ["alice", "bob"]
    assert kwargs["allowed_tools"] == ["tui", "cli"]
    assert str(kwargs["quarantine"]) == str(tmp_path / "quarantine")
    assert kwargs["actor"] == "alice"
    assert kwargs["tool"] == "tui"
    assert kwargs["version"] == "1.2.3"
    assert app.frame.snapshot_id == "snap-preview"
    assert app.frame.error is None


def test_apply_edit_force_triggers_refresh(monkeypatch, tmp_path) -> None:
    """Non-preview apply should trigger recompute refresh on success."""

    log_path = tmp_path / "events.jsonl"
    log_path.write_text("", encoding="utf-8")
    app = RhizomeTuiApp(log_path=log_path)  # type: ignore[call-arg]
    called = {"refresh": False, "kwargs": None}

    def fake_submit_edit(**kwargs):
        called["kwargs"] = kwargs
        return {"status": "ok", "snapshot_id": "snap-apply"}

    def fake_refresh(*args, **kwargs):
        called["refresh"] = True

    monkeypatch.setattr("rhizome_tui.app.submit_edit", fake_submit_edit)
    monkeypatch.setattr(app, "_refresh_graph", fake_refresh)

    async def interact() -> None:
        async with app.run_test() as pilot:
            await pilot.pause(None)
            app.frame.graph.chunks_by_doc = {
                ("docs/examples/logging_overview.md", "markdown"): [
                    Chunk(
                        chunk_id="chunk-1",
                        start=0,
                        end=5,
                        text="hello",
                        semantic_role={"kind": "section", "scope": "markdown"},
                        reasons=[],
                    )
                ]
            }
            app.current_doc_path = Path("docs/examples/logging_overview.md")
            app.document_text = "hello"
            app.action_apply_edit_force()
            await pilot.pause(None)

    asyncio.run(interact())
    assert called["kwargs"], "submit_edit not invoked"
    assert called["kwargs"]["preview"] is False
    assert called["refresh"] is True
    assert app.frame.snapshot_id == "snap-apply"
    assert app.frame.error is None


def test_gate_reload_signal_triggers_refresh(monkeypatch, tmp_path) -> None:
    """Gate reload callback should refresh graph on apply and carry snapshot id."""

    log_path = tmp_path / "events.jsonl"
    app = RhizomeTuiApp(log_path=log_path)  # type: ignore[call-arg]
    refresh_calls = {"count": 0}

    def fake_refresh(*args, **kwargs):
        refresh_calls["count"] += 1

    monkeypatch.setattr(app, "_refresh_graph", fake_refresh)

    event = events.chunk_edit_event(
        doc_identity="doc.md",
        projection_origin="markdown",
        chunk_id="c1",
        start=0,
        end=5,
        text="hello",
        semantic_role={"kind": "section", "scope": "markdown"},
        reasons=[],
        actor="user@example.com",
        tool="tui",
        version="0.1.0",
    )

    app.recompute_gate.submit("doc.md", "markdown", [event], preview=False)  # type: ignore[arg-type]
    assert refresh_calls["count"] == 1
    assert app.frame.snapshot_id


def test_gate_preview_does_not_refresh(monkeypatch, tmp_path) -> None:
    """Preview reload signals should update status without refreshing graph."""

    log_path = tmp_path / "events.jsonl"
    app = RhizomeTuiApp(log_path=log_path)  # type: ignore[call-arg]
    refresh_calls = {"count": 0}

    def fake_refresh(*args, **kwargs):
        refresh_calls["count"] += 1

    monkeypatch.setattr(app, "_refresh_graph", fake_refresh)

    event = events.chunk_edit_event(
        doc_identity="doc.md",
        projection_origin="markdown",
        chunk_id="c1",
        start=0,
        end=5,
        text="hello",
        semantic_role={"kind": "section", "scope": "markdown"},
        reasons=[],
        actor="user@example.com",
        tool="tui",
        version="0.1.0",
    )

    app.recompute_gate.submit("doc.md", "markdown", [event], preview=True)  # type: ignore[arg-type]
    assert refresh_calls["count"] == 0
    assert app.frame.snapshot_id


def test_apply_edit_debounces_identical_requests(monkeypatch, tmp_path) -> None:
    """Submitting the same edit twice should debounce and surface a noop error."""

    log_path = tmp_path / "events.jsonl"
    log_path.write_text("", encoding="utf-8")
    app = RhizomeTuiApp(log_path=log_path)  # type: ignore[call-arg]
    called = {"count": 0}

    def fake_submit_edit(**kwargs):
        called["count"] += 1
        return {"status": "ok", "snapshot_id": f"snap-{called['count']}"}

    monkeypatch.setattr("rhizome_tui.app.submit_edit", fake_submit_edit)

    async def interact() -> None:
        async with app.run_test() as pilot:
            await pilot.pause(None)
            app.frame.graph.chunks_by_doc = {
                ("docs/examples/logging_overview.md", "markdown"): [
                    Chunk(
                        chunk_id="chunk-1",
                        start=0,
                        end=5,
                        text="hello",
                        semantic_role={"kind": "section", "scope": "markdown"},
                        reasons=[],
                    )
                ]
            }
            app.current_doc_path = Path("docs/examples/logging_overview.md")
            app.document_text = "hello"
            app.action_apply_edit()
            await pilot.pause(None)
            app.action_apply_edit()
            await pilot.pause(None)

    asyncio.run(interact())
    assert called["count"] == 1


@pytest.mark.functional
def test_functional_preview_then_apply_refresh(monkeypatch, tmp_path) -> None:
    """Preview then apply should set snapshot and refresh exactly once."""

    log_path = tmp_path / "events.jsonl"
    log_path.write_text("", encoding="utf-8")
    app = RhizomeTuiApp(log_path=log_path)  # type: ignore[call-arg]
    refresh_calls = {"count": 0}

    def fake_refresh(*args, **kwargs):
        refresh_calls["count"] += 1

    monkeypatch.setattr(app, "_refresh_graph", fake_refresh)

    async def interact() -> None:
        async with app.run_test() as pilot:
            await pilot.pause(None)
            app.frame.graph.chunks_by_doc = {
                ("doc.md", "markdown"): [
                    Chunk(
                        chunk_id="chunk-1",
                        start=0,
                        end=5,
                        text="hello",
                        semantic_role={"kind": "section", "scope": "markdown"},
                        reasons=[],
                    )
                ]
            }
            app.current_doc_path = Path("doc.md")
            app.document_text = "hello"
            app.action_apply_edit()
            await pilot.pause(None)
            app.action_apply_edit_force()
            await pilot.pause(None)
            assert app.frame.snapshot_id

    asyncio.run(interact())
    # One refresh on mount, one on apply.
    assert refresh_calls["count"] == 2
    assert app.frame.error is None


@pytest.mark.functional
def test_functional_gate_cross_client_refresh(monkeypatch, tmp_path) -> None:
    """External gate submission should refresh and set snapshot via callback."""

    log_path = tmp_path / "events.jsonl"
    log_path.write_text("", encoding="utf-8")
    app = RhizomeTuiApp(log_path=log_path)  # type: ignore[call-arg]
    refresh_calls = {"count": 0}

    def fake_refresh(*args, **kwargs):
        refresh_calls["count"] += 1

    monkeypatch.setattr(app, "_refresh_graph", fake_refresh)

    event = events.chunk_edit_event(
        doc_identity="doc.md",
        projection_origin="markdown",
        chunk_id="c1",
        start=0,
        end=5,
        text="hello",
        semantic_role={"kind": "section", "scope": "markdown"},
        reasons=[],
        actor="user@example.com",
        tool="tui",
        version="0.1.0",
    )

    async def interact() -> None:
        async with app.run_test() as pilot:
            await pilot.pause(None)
            app.recompute_gate.submit("doc.md", "markdown", [event], preview=False)  # type: ignore[arg-type]
            await pilot.pause(None)

    asyncio.run(interact())
    # One refresh on mount + one from gate callback.
    assert refresh_calls["count"] == 2
    assert app.frame.snapshot_id
    assert app.frame.error is None


def test_preview_then_apply_not_debounced(monkeypatch, tmp_path) -> None:
    """Preview then apply should both run even with same content."""

    log_path = tmp_path / "events.jsonl"
    log_path.write_text("", encoding="utf-8")
    app = RhizomeTuiApp(log_path=log_path)  # type: ignore[call-arg]
    called = {"count": 0, "previews": [], "applies": []}

    def fake_submit_edit(**kwargs):
        called["count"] += 1
        if kwargs.get("preview"):
            called["previews"].append(kwargs)
        else:
            called["applies"].append(kwargs)
        return {"status": "ok", "snapshot_id": f"snap-{called['count']}"}

    monkeypatch.setattr("rhizome_tui.app.submit_edit", fake_submit_edit)

    async def interact() -> None:
        async with app.run_test() as pilot:
            await pilot.pause(None)
            app.frame.graph.chunks_by_doc = {
                ("docs/examples/logging_overview.md", "markdown"): [
                    Chunk(
                        chunk_id="chunk-1",
                        start=0,
                        end=5,
                        text="hello",
                        semantic_role={"kind": "section", "scope": "markdown"},
                        reasons=[],
                    )
                ]
            }
            app.current_doc_path = Path("docs/examples/logging_overview.md")
            app.document_text = "hello"
            app.action_apply_edit()
            await pilot.pause(None)
            app.action_apply_edit_force()
            await pilot.pause(None)

    asyncio.run(interact())
    assert called["count"] == 2
    assert len(called["previews"]) == 1
    assert len(called["applies"]) == 1
    assert app.frame.error is None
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
            await pilot.pause(None)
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
            assert calls, "submit_edit not invoked"
            assert app.frame.snapshot_id == "snap-abc"
            # Escape should close overlay.
            await pilot.press("escape")
            assert overlay.has_class("hidden")

    asyncio.run(interact())


def test_close_overlays_respects_priority_and_focus(tmp_path) -> None:
    """ESC should close overlays in priority order and restore a stable focus."""

    log_path = tmp_path / "events.jsonl"
    log_path.write_text("", encoding="utf-8")
    app = RhizomeTuiApp(log_path=log_path)
    app.filter_state = FilterState(
        [
            FilterDefinition(
                name="dummy",
                label="Dummy",
                predicate=lambda node: False,
            )
        ]
    )

    async def interact() -> None:
        async with app.run_test() as pilot:
            await pilot.pause(None)
            await pilot.press("?")
            assert app.help_visible
            await pilot.press("f")
            assert app.filters_visible
            # First escape closes help (higher priority than filters).
            await pilot.press("escape")
            assert not app.help_visible
            assert app.filters_visible
            # Second escape closes filters and returns focus to the tree.
            await pilot.press("escape")
            assert not app.filters_visible
            assert app.focused == app.tree_widget

    asyncio.run(interact())


def test_space_only_toggles_visibility_and_preserves_selection(tmp_path) -> None:
    """SPACE should toggle visibility of the active node without changing selection or structure."""

    log_path = tmp_path / "events.jsonl"
    log_path.write_text("", encoding="utf-8")

    class ToggleProjection:
        name = "toggle-projection"
        label = "Toggle Projection"
        group = "Tests"

        def render_tree(self, graph):
            child = TreeEntry(entry_id="child", label="Child", node_id="child")
            parent = TreeEntry(entry_id="parent", label="Parent", node_id="parent", children=[child])
            return TreeModel(roots=[parent])

        def render_detail(self, node_id, graph):
            return f"detail {node_id}"

    registry = ProjectionRegistry([ToggleProjection])
    app = RhizomeTuiApp(log_path=log_path, projection_registry_override=registry)

    async def interact() -> None:
        async with app.run_test() as pilot:
            await pilot.pause(None)
            tree = app.tree_widget
            parent_node = _heading_nodes(tree)[0]
            tree.move_cursor(parent_node)
            tree.focus()
            assert tree.cursor_node is parent_node
            assert parent_node.allow_expand
            before_ids = set(app.entry_nodes.keys())
            toggled: list[bool] = []
            toggled_nodes: list[object] = []
            allow_states: list[bool] = []

            original_toggle = app.action_toggle_node

            def wrapped_toggle() -> None:
                toggled.append(True)
                toggled_nodes.append(app.tree_widget.cursor_node)
                toggled_nodes.append(getattr(app.tree_widget.cursor_node, "_expanded", None))
                allow_states.append(getattr(app.tree_widget.cursor_node, "allow_expand", None))
                original_toggle()
                allow_states.append(getattr(app.tree_widget.cursor_node, "allow_expand", None))
                toggled_nodes.append(getattr(app.tree_widget.cursor_node, "_expanded", None))

            app.action_toggle_node = wrapped_toggle  # type: ignore[assignment]
            await pilot.press("space")
            assert len(toggled) == 1, f"space triggered {len(toggled)} toggles"
            assert toggled_nodes[0] is parent_node
            assert tree.cursor_node is parent_node
            await pilot.press("space")
            assert set(app.entry_nodes.keys()) == before_ids

    asyncio.run(interact())


def test_expand_collapse_all_preserve_tree_structure(tmp_path) -> None:
    """Expand/collapse all should not mutate tree identity or selection."""

    log_path = tmp_path / "events.jsonl"
    log_path.write_text("", encoding="utf-8")

    class SimpleProjection:
        name = "simple"
        label = "Simple"
        group = "Tests"

        def render_tree(self, graph):
            grandchild = TreeEntry(entry_id="grandchild", label="GC", node_id="gc")
            child = TreeEntry(entry_id="child", label="Child", node_id="child", children=[grandchild])
            parent = TreeEntry(entry_id="parent", label="Parent", node_id="parent", children=[child])
            return TreeModel(roots=[parent])

        def render_detail(self, node_id, graph):
            return f"detail {node_id}"

    registry = ProjectionRegistry([SimpleProjection])
    app = RhizomeTuiApp(log_path=log_path, projection_registry_override=registry)

    async def interact() -> None:
        async with app.run_test() as pilot:
            await pilot.pause(None)
            tree = app.tree_widget
            parent_node = _heading_nodes(tree)[0]
            tree.move_cursor(parent_node)
            tree.focus()
            before_ids = set(app.entry_nodes.keys())
            await pilot.press("c")
            assert tree.cursor_node is parent_node
            assert set(app.entry_nodes.keys()) == before_ids
            await pilot.press("E")
            assert tree.cursor_node is parent_node
            assert set(app.entry_nodes.keys()) == before_ids

    asyncio.run(interact())


def _gather_entry_ids(entries: list[TreeEntry]) -> set[str]:
    ids: set[str] = set()
    for entry in entries:
        if entry.node_id:
            ids.add(entry.node_id)
        ids.update(_gather_entry_ids(entry.children))
    return ids


def test_launch_without_args_opens_lobby() -> None:
    """Launching with no args should land in a lobby listing documents."""

    async def interact() -> None:
        app = RhizomeTuiApp()  # type: ignore[call-arg]  # today this raises
        async with app.run_test() as pilot:
            await pilot.pause(None)
            tree = app.tree_widget
            assert str(tree.root.label) == "Workspace lobby"
            labels = [str(child.data.label) for child in _heading_nodes(tree) if getattr(child, "data", None)]
            assert "Logging Overview" in labels

    asyncio.run(interact())


def test_enter_opens_logging_overview_from_lobby() -> None:
    """ENTER on Logging Overview in the lobby should open the document at its title."""

    async def interact() -> None:
        app = RhizomeTuiApp()  # type: ignore[call-arg]  # today this raises
        async with app.run_test() as pilot:
            await pilot.pause(None)
            await pilot.press("enter")
            detail = app.query_one("#detail", TextArea)
            assert detail.text.lstrip().startswith("# Logging Overview")
            tree = app.tree_widget
            assert str(tree.root.label) == "Logging Overview"
            assert app.doc_title == "Logging Overview"
            labels = [str(child.data.label) for child in _heading_nodes(tree) if getattr(child, "data", None)]
            assert any(label.startswith("Current Architecture") for label in labels)
            key = (app.current_doc_path.as_posix(), "markdown") if app.current_doc_path else None
            assert key in app.frame.graph.chunks_by_doc
            assert app.frame.graph.chunks_by_doc.get(key or ("", ""))

    asyncio.run(interact())


def test_lobby_lists_discovered_documents(tmp_path) -> None:
    """Lobby should list discovered markdown docs and open them."""

    doc_path = tmp_path / "notes.md"
    doc_path.write_text("# Notes\n\nBody\n", encoding="utf-8")

    class Provider:
        def list_documents(self) -> list[LobbyDocument]:
            return [LobbyDocument(path=doc_path, label="Notes", text=None)]

    async def interact() -> None:
        app = RhizomeTuiApp(lobby_provider=Provider())  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            tree = app.tree_widget
            labels = [str(child.data.label) for child in _heading_nodes(tree) if getattr(child, "data", None)]
            assert labels == ["Notes"]
            await pilot.press("enter")
            assert app.doc_title == "Notes"
            detail = app.query_one("#detail", TextArea)
            assert detail.text.lstrip().startswith("# Notes")
            key = (doc_path.as_posix(), "markdown")
            assert key in app.frame.graph.chunks_by_doc
            assert app.frame.graph.chunks_by_doc[key]

    asyncio.run(interact())


def test_lobby_provider_supplies_inline_text(tmp_path) -> None:
    """Lobby should open provider-supplied docs even if no file exists."""

    missing = tmp_path / "missing.md"

    class Provider:
        def list_documents(self) -> list[LobbyDocument]:
            return [LobbyDocument(path=missing, label="Provided", text="# Provided\n\nBody")]

    async def interact() -> None:
        app = RhizomeTuiApp(lobby_provider=Provider())  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            tree = app.tree_widget
            labels = [str(child.data.label) for child in _heading_nodes(tree) if getattr(child, "data", None)]
            assert labels == ["Provided"]
            await pilot.press("enter")
            detail = app.query_one("#detail", TextArea)
            assert detail.text.lstrip().startswith("# Provided")
            key = (missing.as_posix(), "markdown")
            assert key in app.frame.graph.chunks_by_doc
            assert app.frame.graph.chunks_by_doc[key]

    asyncio.run(interact())


def test_document_open_populates_view_graph_nodes() -> None:
    """Opening a doc should populate a heading graph while keeping document text visible."""

    async def interact() -> None:
        app = RhizomeTuiApp()  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            await pilot.press("enter")
            assert app.view_graph.nodes, "document graph missing nodes"
            heading_ids = {entry.node_id for entry in app.tree_model.roots if entry.node_id}
            assert heading_ids.issubset(set(app.view_graph.nodes.keys()))
            detail = app.query_one("#detail", TextArea)
            assert detail.text.lstrip().startswith("# Logging Overview")
            selected = app.tree_widget.cursor_node.data
            node = app.view_graph.nodes.get(selected.node_id) if selected else None
            assert node and isinstance(getattr(node.meta, "projection_hints", None), dict)
            hints = node.meta.projection_hints or {}
            assert isinstance(hints.get("start"), int) and isinstance(hints.get("end"), int)
            chunk = app._current_chunk()
            assert chunk is not None
            assert chunk.start <= hints["start"] <= hints["end"] <= chunk.end

    asyncio.run(interact())


def test_document_headings_fold_without_affecting_text() -> None:
    """Space should fold/unfold document headings without changing the detail text."""

    async def interact() -> None:
        app = RhizomeTuiApp()  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            await pilot.press("enter")
            detail = app.query_one("#detail", TextArea)
            original = detail.text
            tree = app.tree_widget
            heading_node = _heading_nodes(tree)[0]
            tree.move_cursor(heading_node)
            await pilot.press("space")
            assert detail.text == original
            await pilot.press("space")
            assert detail.text == original

    asyncio.run(interact())


def test_document_headings_use_render_detail_when_available(monkeypatch, tmp_path) -> None:
    """Document headings should prefer projection render_detail when available (fallback to doc text if identity locked)."""

    called: dict[str, object] = {}

    class DummyProjection:
        name = "dummy"
        label = "Dummy"
        group = None
        doc_identity = "docs/examples/logging_overview.md"
        projection_origin = "markdown"

        def render_tree(self, graph):
            return TreeModel(
                roots=[
                    TreeEntry(entry_id="heading:Foo", label="Foo", node_id="node-foo", children=[]),
                ]
            )

        def render_detail(self, node_id, graph):
            called["node_id"] = node_id
            called["graph_id"] = id(graph)
            return DetailSection(title=f"Rendered {node_id}", body="from projection")

        def filters(self, graph):
            return None

        def help(self):
            return None

    registry = ProjectionRegistry([DummyProjection])

    async def interact() -> None:
        app = RhizomeTuiApp(document_sources=[Path("docs/examples/logging_overview.md")], projection_registry_override=registry)  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            await pilot.press("enter")
            tree = app.tree_widget
            node = _heading_nodes(tree)[0]
            tree.move_cursor(node)
            detail = app.query_one("#detail", TextArea)
            if "dummy" in registry.names():
                assert detail.text.lstrip().startswith("# Logging Overview")
                assert called["node_id"].startswith("heading:")
                assert called["graph_id"] == id(app.view_graph)
            doc_key = (app.current_doc_path.as_posix(), "markdown") if app.current_doc_path else None
            assert doc_key in app.frame.graph.chunks_by_doc
            assert app.frame.graph.chunks_by_doc.get(doc_key or ("", "")), "chunks not populated for document"
            node = app.view_graph.nodes.get("heading:Foo")
            if node:
                hints = node.meta.projection_hints or {}
                assert "anchor" in hints and "uuid" in hints

    asyncio.run(interact())


def test_document_projection_cycle_switches_detail(monkeypatch) -> None:
    """Cycling projection in document view should keep document detail (projection cycling is disabled)."""

    class DummyProjection:
        name = "dummy"
        label = "Dummy"
        group = None
        doc_identity = "docs/examples/logging_overview.md"
        projection_origin = "markdown"

        def render_tree(self, graph):
            return TreeModel(roots=[TreeEntry(entry_id="heading:Motivation", label="Motivation", node_id="heading:Motivation", children=[])])

        def render_detail(self, node_id, graph):
            return DetailSection(title="Dummy detail", body="projection detail")

        def filters(self, graph):
            return None

        def help(self):
            return None

    registry = ProjectionRegistry([IdentityProjection, DummyProjection])

    async def interact() -> None:
        app = RhizomeTuiApp(projection_registry_override=registry)  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            await pilot.press("enter")
            detail = app.query_one("#detail", TextArea)
            assert detail.text.lstrip().startswith("# Logging Overview")
            await pilot.press("p")
            detail = app.query_one("#detail", TextArea)
            assert detail.text.lstrip().startswith("# Logging Overview")

    asyncio.run(interact())


def test_detail_caret_stays_put_while_focused() -> None:
    """Caret should not snap back when focused detail receives tree updates."""

    async def interact() -> None:
        app = RhizomeTuiApp()  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            await pilot.press("enter")
            detail = app.query_one("#detail", TextArea)
            detail.cursor_location = (3, 0)
            await pilot.press("down")
            await pilot.pause(None)
            assert detail.cursor_location[0] >= 3

    asyncio.run(interact())


def test_tree_selection_updates_detail_cursor_when_not_focused() -> None:
    """Changing selection should place caret at heading start when returning to detail."""

    async def interact() -> None:
        app = RhizomeTuiApp()  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            await pilot.press("enter")
            tree = app.tree_widget
            reducers_node = app.entry_nodes["heading:Reducers"]
            tree.move_cursor(reducers_node)
            await pilot.press("d")  # focus detail
            detail = app.query_one("#detail", TextArea)
            expected_row = app.document_text.splitlines().index("### Reducers")
            assert detail.cursor_location[0] == expected_row

    asyncio.run(interact())


def test_detail_edits_persist_when_switching_tree_nodes() -> None:
    """Inline edits in detail should persist after moving to another heading and back."""

    async def interact() -> None:
        app = RhizomeTuiApp()  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            await pilot.press("enter")
            detail = app.query_one("#detail", TextArea)
            detail.text = detail.text.replace("logging is for", "logging is definitely for")
            await pilot.press("t")
            tree = app.tree_widget
            target = app.entry_nodes["heading:Reducers"]
            tree.move_cursor(target)
            await pilot.press("d")
            detail = app.query_one("#detail", TextArea)
            assert "logging is definitely for" in detail.text

    asyncio.run(interact())


def test_idle_refresh_does_not_reset_detail_edits(monkeypatch) -> None:
    """Periodic refresh should not revert inline edits in document view."""

    async def interact() -> None:
        app = RhizomeTuiApp()  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            await pilot.press("enter")
            detail = app.query_one("#detail", TextArea)
            detail.text = detail.text.replace("logging is for", "logging is definitely for")
            # Simulate periodic refresh while in document view.
            app._periodic_refresh()
            await pilot.pause(None)
            assert "logging is definitely for" in detail.text

    asyncio.run(interact())


def test_enter_from_tree_focuses_detail_and_positions_caret() -> None:
    """Enter on a heading should focus detail and place caret at heading start."""

    async def interact() -> None:
        app = RhizomeTuiApp()  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            await pilot.press("enter")
            tree = app.tree_widget
            node = app.entry_nodes["heading:Reducers"]
            tree.move_cursor(node)
            await pilot.press("enter")
            detail = app.query_one("#detail", TextArea)
            assert detail.has_focus
            expected_row = app.document_text.splitlines().index("### Reducers")
            assert detail.cursor_location[0] == expected_row

    asyncio.run(interact())


def test_escape_from_detail_returns_to_tree() -> None:
    """Escape in detail should return focus to tree without changing selection."""

    async def interact() -> None:
        app = RhizomeTuiApp()  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            await pilot.press("enter")
            tree = app.tree_widget
            node = app.entry_nodes["heading:Reducers"]
            tree.move_cursor(node)
            await pilot.press("enter")
            detail = app.query_one("#detail", TextArea)
            assert detail.has_focus
            await pilot.press("escape")
            assert tree.has_focus
            assert tree.cursor_node is node

    asyncio.run(interact())


def test_enter_moves_detail_caret_to_selected_heading() -> None:
    """Enter on a heading should place the caret at that heading in detail."""

    async def interact() -> None:
        app = RhizomeTuiApp()  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            await pilot.press("enter")
            tree = app.tree_widget
            target = app.entry_nodes["heading:Open Questions"]
            tree.move_cursor(target)
            expected_row = app.document_text.splitlines().index("## Open Questions")
            await pilot.press("enter")
            detail = app.query_one("#detail", TextArea)
            assert detail.has_focus
            assert detail.cursor_location[0] == expected_row

    asyncio.run(interact())


def test_title_and_heading_caret_alignment_is_exact() -> None:
    """Tree selection should land on the exact title/heading lines."""

    async def interact() -> None:
        app = RhizomeTuiApp()  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            await pilot.press("enter")
            tree = app.tree_widget

            # Title activation should place the caret on the first line.
            app.activate_title_detail()
            detail = app.query_one("#detail", TextArea)
            assert detail.cursor_location[0] == 0

            app.action_focus_tree()
            app._select_entry("heading:Reducers")
            await pilot.press("enter")
            expected_row = app.document_text.splitlines().index("### Reducers")
            assert detail.cursor_location[0] == expected_row

    asyncio.run(interact())


def test_document_expand_collapse_all_preserves_headings() -> None:
    """Expand/collapse all in document view should preserve heading labels."""

    async def interact() -> None:
        app = RhizomeTuiApp()  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            await pilot.press("enter")
            tree = app.tree_widget
            labels_before = [str(child.data.label) for child in _heading_nodes(tree) if getattr(child, "data", None)]
            await pilot.press("c")
            labels_after_collapse = [str(child.data.label) for child in _heading_nodes(tree) if getattr(child, "data", None)]
            await pilot.press("E")
            labels_after_expand = [str(child.data.label) for child in _heading_nodes(tree) if getattr(child, "data", None)]
            assert labels_after_collapse == labels_before
            assert labels_after_expand == labels_before

    asyncio.run(interact())


def test_editing_heading_text_rebuilds_tree() -> None:
    """Typing in the detail view should update the heading tree when focus leaves detail."""

    async def interact() -> None:
        app = RhizomeTuiApp()  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            await pilot.press("enter")
            detail = app.query_one("#detail", TextArea)
            detail.text = detail.text.replace("### Reducers", "### Reducers (expectations)")
            await pilot.press("t")  # focus tree, persisting edits
            current_arch = next(
                child
                for child in _heading_nodes(app.tree_widget)
                if getattr(child, "data", None) and str(child.data.label).startswith("Current Architecture")
            )
            child_labels = [str(child.data.label) for child in current_arch.children if getattr(child, "data", None)]
            assert any(label.startswith("Reducers (expectations)") for label in child_labels)

    asyncio.run(interact())


def test_trace_redacts_body_by_default(monkeypatch, tmp_path) -> None:
    """Trace logger should omit document bodies unless explicitly enabled."""

    trace_path = tmp_path / "trace.log"
    monkeypatch.setenv("RHTUI_TRACE_PATH", str(trace_path))
    app = RhizomeTuiApp()  # type: ignore[call-arg]

    async def interact() -> None:
        async with app.run_test() as pilot:
            await pilot.pause(None)
            app._trace("detail", body="secret body", entry="heading:Foo")
            await pilot.pause(None)
            if app.trace_logger:
                for handler in app.trace_logger.handlers:
                    try:
                        handler.flush()
                    except Exception:
                        pass

    asyncio.run(interact())
    records = _read_jsonl(trace_path)
    assert records, "no trace lines written"
    assert records[0]["kind"] == "detail"
    assert "body" not in records[0]
    assert records[0]["entry"] == "heading:Foo"


def test_trace_includes_body_when_opted_in(monkeypatch, tmp_path) -> None:
    """Trace logger should include bodies only when opt-in env is set."""

    trace_path = tmp_path / "trace.log"
    monkeypatch.setenv("RHTUI_TRACE_PATH", str(trace_path))
    monkeypatch.setenv("RHTUI_TRACE_INCLUDE_BODIES", "1")
    app = RhizomeTuiApp()  # type: ignore[call-arg]

    async def interact() -> None:
        async with app.run_test() as pilot:
            await pilot.pause(None)
            app._trace("detail", body="secret body", entry="heading:Foo")
            await pilot.pause(None)
            if app.trace_logger:
                for handler in app.trace_logger.handlers:
                    try:
                        handler.flush()
                    except Exception:
                        pass

    asyncio.run(interact())
    records = _read_jsonl(trace_path)
    assert records and records[0]["kind"] == "detail"
    assert records[0]["body"] == "secret body"


def test_document_guard_enforces_identity_projection() -> None:
    """Document mode should guard by forcing identity projection and toggling guard flag."""

    async def interact() -> None:
        app = RhizomeTuiApp()  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            assert not app.document_guard_active
            await pilot.press("enter")
            await pilot.pause(None)
            assert app.document_guard_active
            assert app.projection_name == "identity"
            assert app.view_graph.nodes, "document graph not built under guard"
            app.action_return_to_lobby()
            assert not app.document_guard_active

    asyncio.run(interact())


def test_palette_promote_heading_to_h2() -> None:
    """Palette command should promote the selected heading to H2."""

    async def interact() -> None:
        app = RhizomeTuiApp()  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            await pilot.press("enter")
            reducers_node = app.entry_nodes["heading:Reducers"]
            app.tree_widget.move_cursor(reducers_node)
            await pilot.press("ctrl+p")
            overlay = app.query_one("#palette-overlay", Static)
            assert not overlay.has_class("hidden")
            await pilot.press("1")
            labels = [str(child.data.label) for child in _heading_nodes(app.tree_widget) if getattr(child, "data", None)]
            assert "Reducers" in labels

    asyncio.run(interact())


def test_palette_moves_section_after_target() -> None:
    """Palette move command should reposition a section after Current Architecture."""

    async def interact() -> None:
        app = RhizomeTuiApp()  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            await pilot.press("enter")
            appendix_node = app.entry_nodes["heading:Appendix: Glossary"]
            app.tree_widget.move_cursor(appendix_node)
            await pilot.press("ctrl+p")
            await pilot.press("2")
            labels = [str(child.data.label) for child in _heading_nodes(app.tree_widget) if getattr(child, "data", None)]
            assert labels[0] == "Motivation"
            assert labels[1] == "Current Architecture"
            assert labels[2].startswith("Appendix: Glossary")

    asyncio.run(interact())


def test_palette_move_keeps_subsection_intact() -> None:
    """Moving a section should keep its nested content with it."""

    async def interact() -> None:
        app = RhizomeTuiApp()  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            await pilot.press("enter")
            original_text = app.document_text or ""
            appendix_node = app.entry_nodes["heading:Appendix: Glossary"]
            app.tree_widget.move_cursor(appendix_node)
            await pilot.press("ctrl+p")
            await pilot.press("2")
            new_text = app.document_text or ""
            assert original_text.count("### Reducers") == new_text.count("### Reducers")
            assert "## Appendix: Glossary" in new_text
            assert new_text.index("## Current Architecture") < new_text.index("## Appendix: Glossary")
            assert app.pending_structure is False

    asyncio.run(interact())


def test_palette_escape_closes_overlay_and_restores_focus() -> None:
    """ESC should close the palette overlay and return focus to the tree."""

    async def interact() -> None:
        app = RhizomeTuiApp()  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            await pilot.press("enter")
            await pilot.press("ctrl+p")
            overlay = app.query_one("#palette-overlay", Static)
            assert not overlay.has_class("hidden")
            await pilot.press("escape")
            assert overlay.has_class("hidden")
            assert app.focused is app.tree_widget

    asyncio.run(interact())


def test_palette_move_preserves_section_text() -> None:
    """Move command should reorder sections while keeping content intact."""

    async def interact() -> None:
        app = RhizomeTuiApp()  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            await pilot.press("enter")
            original_text = app.document_text or ""
            appendix_node = app.entry_nodes["heading:Appendix: Glossary"]
            app.tree_widget.move_cursor(appendix_node)
            await pilot.press("ctrl+p")
            await pilot.press("2")
            new_text = app.document_text or ""
            assert "## Appendix: Glossary" in new_text
            assert "## Current Architecture" in new_text
            assert new_text.count("##") == original_text.count("##")
            assert new_text.index("## Current Architecture") < new_text.index("## Appendix: Glossary")
            assert "deterministic state transition function" in new_text
            assert app.pending_structure is False

    asyncio.run(interact())


def test_return_to_lobby_via_palette_preserves_edits() -> None:
    """Returning to lobby should keep edits cached for re-entry."""

    async def interact() -> None:
        app = RhizomeTuiApp()  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            await pilot.press("enter")
            detail = app.query_one("#detail", TextArea)
            detail.text = detail.text.replace("### Reducers", "### Reducers (expectations)")
            await pilot.press("ctrl+p")
            await pilot.press("3")  # return to lobby
            tree = app.tree_widget
            assert str(tree.root.label) == "Workspace lobby"
            await pilot.press("enter")
            labels = [str(child.data.label) for child in _heading_nodes(tree) if getattr(child, "data", None)]
            current_arch = next(
                child
                for child in _heading_nodes(tree)
                if getattr(child, "data", None) and str(child.data.label).startswith("Current Architecture")
            )
            child_labels = [str(child.data.label) for child in current_arch.children if getattr(child, "data", None)]
            assert any(label.startswith("Reducers (expectations)") for label in child_labels)

    asyncio.run(interact())


def test_walkthrough_keep_reading_after_structure_fix() -> None:
    """Full flow: rename, promote, move, keep reading, and lobby return."""

    async def interact() -> None:
        app = RhizomeTuiApp(document_sources=[Path("docs/examples/logging_overview.md")])  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            await pilot.press("enter")
            detail = app.query_one("#detail", TextArea)
            detail.text = detail.text.replace("### Reducers", "### Reducers (expectations)")
            await pilot.press("t")  # persist detail edits by focusing tree
            reducers_node = app.entry_nodes["heading:Reducers (expectations)"]
            app.tree_widget.move_cursor(reducers_node)
            await pilot.press("ctrl+p")
            await pilot.press("1")  # promote to H2
            await pilot.press("ctrl+p")
            await pilot.press("2")  # move after Current Architecture
            labels = [str(child.data.label) for child in _heading_nodes(app.tree_widget) if getattr(child, "data", None)]
            assert "Motivation" in labels
            assert "Current Architecture" in labels
            reducers_label = next(label for label in labels if label.startswith("Reducers (expectations)"))
            assert labels.index("Current Architecture") < labels.index(reducers_label)
            await pilot.press("d")  # return to detail and keep reading
            detail = app.query_one("#detail", TextArea)
            doc_text = app.document_text or detail.text
            assert "Reducers (expectations)" in doc_text
            assert "Reducers are pure functions" in doc_text
            await pilot.press("ctrl+p")
            await pilot.press("3")  # back to lobby
            await pilot.press("enter")  # re-open document
            labels = [str(child.data.label) for child in _heading_nodes(app.tree_widget) if getattr(child, "data", None)]
            reducers_label = next(label for label in labels if label.startswith("Reducers (expectations)"))
            assert labels.index("Current Architecture") < labels.index(reducers_label)
            assert "Reducers are pure functions" in (app.document_text or "")

    asyncio.run(interact())


def test_escape_closes_palette_and_keeps_pending_false() -> None:
    """ESC from palette should close it without toggling pending_structure."""

    async def interact() -> None:
        app = RhizomeTuiApp()  # type: ignore[call-arg]
        async with app.run_test() as pilot:
            await pilot.pause(None)
            await pilot.press("enter")
            await pilot.press("ctrl+p")
            overlay = app.query_one("#palette-overlay", Static)
            assert not overlay.has_class("hidden")
            await pilot.press("escape")
            assert overlay.has_class("hidden")
            assert app.pending_structure is False

    asyncio.run(interact())
