"""Textual-based viewer for the minimal projection TUI."""

from __future__ import annotations

import logging
import json
from datetime import datetime, timezone
import os
from pathlib import Path
import itertools
import re
from typing import Dict, List, Optional, Protocol, NamedTuple
from textual import events
from textual.app import App, ComposeResult
from textual.containers import Container
from textual.binding import Binding
from textual.widget import Widget
from textual.widgets import Input, Static, TextArea, Tree
from textual.widgets._tree import TreeNode

from rhizome.graph import BackboneGraph, GraphEdge
from rhizome.nodes import BodySection, MetaSection, Node, SemanticSection
from rhizome.projection.identity import tag_for_origin
from rhizome.tools.chunker import Chunk, segment_text
from rhizome.porcelain.tui_bridge import submit_edit
from rhizome.porcelain.gate import RecomputeGate
from rhizome.workspace import resolve_workspace_context, WorkspaceContext

from rhizome_tui.projection import Projection, TreeEntry, TreeModel, projection_registry
from rhizome_tui.substrate import (
    BundleSource,
    DetailDocument,
    DetailSection,
    FocusState,
    GraphFrame,
    GraphSource,
    FilterState,
    LogSource,
    ReducerSource,
    SnapshotSource,
)


class EditInput(Input):
    """Input that forwards overlay keys to the app even while focused."""

    async def on_key(self, event) -> None:  # type: ignore[override]
        app = getattr(self, "app", None)
        if app and hasattr(app, "action_apply_edit") and event.key in ("x", "X"):
            if event.key == "x":
                app.action_apply_edit()
            else:
                app.action_apply_edit_force()
            event.stop()
            return
        if app and hasattr(app, "action_close_overlays") and event.key == "escape":
            app.action_close_overlays()
            event.stop()
            return
        # Defer to default Input handling for all other keys.
        await Input._on_key(self, event)


class DocumentTree(Tree):
    """Tree that forwards space to toggle visibility via the app."""

    async def on_key(self, event) -> None:  # type: ignore[override]
        app = getattr(self, "app", None)
        if app and hasattr(app, "_trace"):
            try:
                current = self.cursor_node.data.entry_id if self.cursor_node and getattr(self.cursor_node, "data", None) else None
            except Exception:
                current = None
            app._trace("key", source="tree", key=event.key, current=current, focus=getattr(app.focus_state, "current", None))
        if event.key == "up" and app and hasattr(app, "focus_title_if_first_row"):
            if app.focus_title_if_first_row():
                event.stop()
                return
        if event.key == "space" and app and hasattr(app, "action_toggle_node"):
            app.action_toggle_node()
            event.stop()
            return
        if event.key in ("enter", "return") and app and hasattr(app, "action_open_selection"):
            app.action_open_selection()
            event.stop()
            return
        # Fall back to Tree's internal key handling.
        await Tree._on_key(self, event)  # type: ignore[attr-defined]


class DocumentTitle(Static):
    """Focusable document title above the tree."""

    can_focus = True

    async def on_mouse_up(self, event: events.MouseUp) -> None:  # type: ignore[override]
        self.focus()
        event.stop()
        app = getattr(self, "app", None)
        if app and hasattr(app, "_trace"):
            app._trace("focus_title", reason="mouse_up", focus="title")

    async def on_mouse_down(self, event: events.MouseDown) -> None:  # type: ignore[override]
        self.focus()
        event.stop()
        app = getattr(self, "app", None)
        if app and hasattr(app, "_trace"):
            app._trace("focus_title", reason="mouse_down", focus="title")

    async def on_click(self, event: events.Click) -> None:  # type: ignore[override]
        app = getattr(self, "app", None)
        if app and hasattr(app, "activate_title_detail"):
            app.activate_title_detail()
            event.stop()
            if hasattr(app, "_trace"):
                app._trace("activate_title", method="click")

    async def on_key(self, event) -> None:  # type: ignore[override]
        app = getattr(self, "app", None)
        if app:
            if hasattr(app, "_trace"):
                app._trace("key", source="title", key=getattr(event, "key", None), focus="title")
            if event.key in ("enter", "return") and hasattr(app, "activate_title_detail"):
                app.activate_title_detail()
                event.stop()
                return
            if event.key in ("down", "up") and hasattr(app, "focus_first_tree_entry"):
                app.focus_first_tree_entry()
                event.stop()
                return
            if event.key == "left" and hasattr(app, "action_return_to_lobby"):
                app.action_return_to_lobby()
                event.stop()
                return
        # Static has no default on_key implementation; swallow unhandled keys.


class _LobbySource(GraphSource):
    """Minimal graph source placeholder for the lobby state."""

    def mtime(self) -> float:
        return 0.0

    def label(self) -> str:
        return "workspace lobby"

    def load(self) -> GraphFrame:
        return GraphFrame(BackboneGraph(), 0, None, None, "static", "lobby")


class LobbyDocument(NamedTuple):
    """Document surfaced in the lobby."""

    path: Path
    label: str
    text: Optional[str] = None


class LobbyProvider(Protocol):
    """Provide discoverable documents for the lobby."""

    def list_documents(self) -> List[LobbyDocument]:
        ...


class _DefaultLobbyProvider:
    """File-based lobby provider that scans docs/examples for markdown docs."""

    def list_documents(self) -> List[LobbyDocument]:
        docs = sorted(Path("docs/examples").glob("*.md"))
        return [
            LobbyDocument(path=path, label=path.stem.replace("_", " ").title(), text=None) for path in docs
        ]


class RhizomeTuiApp(App):
    """Minimal textual application that renders the identity projection."""

    CSS = """
    Screen {
        background: $surface;
    }
    #main {
        layout: horizontal;
        padding: 1;
    }
    #tree-pane {
        layout: vertical;
        width: 40%;
    }
    #tree-title {
        padding: 0 1;
        height: 3;
        content-align: left middle;
        border: round $primary;
        background: $surface;
    }
    #tree-title:focus {
        border: round $accent;
        background: $accent 10%;
        color: $text;
    }
    Tree {
        width: 100%;
        border: round $primary;
    }
    #detail {
        border: round $primary;
        padding: 1;
    }
    #status {
        dock: bottom;
        height: 1;
        padding: 0 1;
        background: $surface;
        color: $text;
    }
    #help-overlay, #filter-overlay, #edit-overlay {
        width: 60%;
        max-height: 70%;
        dock: top;
        margin: 1;
        padding: 1;
        border: round $accent;
        background: $surface;
        layer: overlay;
    }
    #help-overlay {
        align: left top;
    }
    #filter-overlay {
        align: left top;
    }
    #help-overlay.hidden, #filter-overlay.hidden {
        display: none;
    }
    #edit-overlay {
        align: left top;
    }
    #edit-overlay.hidden {
        display: none;
    }
    """

    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("r", "refresh", "Reload source"),
        Binding("enter", "open_selection", "Open selection"),
        Binding("return", "open_selection", "Open selection"),
        Binding("ctrl+p", "toggle_palette", "Command palette", priority=True),
        Binding("x", "apply_edit", "Apply edit preview", priority=True),
        Binding("X", "apply_edit_force", "Apply edit", priority=True),
        Binding("e", "toggle_edit_overlay", "Edit chunk", priority=True),
        Binding("p", "cycle_projection", "Switch projection"),
        Binding("space", "toggle_node", "Toggle branch", priority=True),
        Binding("E", "expand_all", "Expand all branches"),
        Binding("c", "collapse_all", "Collapse all branches"),
        Binding("t", "focus_tree", "Focus tree"),
        Binding("d", "focus_detail", "Focus detail"),
        Binding("tab", "cycle_focus", "Cycle focus"),
        Binding("f", "toggle_filters_overlay", "Show filters"),
        Binding("1", "toggle_filter_1", "Toggle filter 1"),
        Binding("2", "toggle_filter_2", "Toggle filter 2"),
        Binding("3", "toggle_filter_3", "Toggle filter 3"),
        Binding("4", "toggle_filter_4", "Toggle filter 4"),
        Binding("5", "toggle_filter_5", "Toggle filter 5"),
        Binding("6", "toggle_filter_6", "Toggle filter 6"),
        Binding("7", "toggle_filter_7", "Toggle filter 7"),
        Binding("8", "toggle_filter_8", "Toggle filter 8"),
        Binding("9", "toggle_filter_9", "Toggle filter 9"),
        Binding("u", "toggle_uuid_suffix", "Toggle UUID suffix"),
        Binding("?", "toggle_help", "Show help"),
        Binding("escape", "close_overlays", "Close overlay", priority=True, show=False),
    ]

    def _configure_textual_log_file(self) -> None:
        """Attach a file handler when TEXTUAL_LOG_FILE is set."""

        env_log_path = os.environ.get("TEXTUAL_LOG_FILE")
        if not env_log_path:
            return
        try:
            log_path = Path(env_log_path)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            handler = logging.FileHandler(log_path)
            formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
            handler.setFormatter(formatter)
            self._log_file_handler = handler
            level = os.environ.get("TEXTUAL_LOG_LEVEL", "INFO").upper()
            self._log_file_level = level
            if handler not in self.log.handlers:
                self.log.addHandler(handler)
            try:
                self.log.setLevel(level)
            except Exception:
                self.log.setLevel(logging.INFO)
            self.log.info("textual file logging enabled path=%s level=%s", log_path, level)
        except Exception:
            # Silent fail: logging to file is best-effort.
            return

    frame: GraphFrame
    tree_model: TreeModel
    selected_entry_id: Optional[str]
    last_mtime: Optional[float]
    entry_nodes: Dict[str, TreeNode]
    projection_name: str
    active_projection: Projection
    show_uuid_suffix: bool
    help_widget: Static
    filter_overlay_widget: Static
    edit_overlay_widget: Static
    edit_text_input: Input
    edit_role_input: Input
    help_visible: bool
    filters_visible: bool
    edit_visible: bool
    palette_visible: bool
    last_focus: Optional[Widget]
    tree_widget: Tree
    detail_widget: TextArea
    status_widget: Static
    focus_state: FocusState
    filter_state: Optional[FilterState]
    document_sources: List[LobbyDocument]
    lobby_provider: LobbyProvider
    view_graph: BackboneGraph
    in_lobby: bool
    lobby_items: list[TreeEntry]
    lobby_documents: Dict[str, LobbyDocument]
    document_text: Optional[str]
    doc_title: Optional[str]
    current_doc_path: Optional[Path]
    doc_cache: Dict[str, str]
    last_detail_entry_id: Optional[str]
    last_detail_projection: Optional[str]
    palette_commands: list[tuple[str, str]]
    pending_structure: bool

    def __init__(
        self,
        log_path: Path | None = None,
        snapshot_path: Path | None = None,
        bundle_path: Path | None = None,
        document_sources: Optional[list[Path]] = None,
        lobby_provider: Optional[LobbyProvider] = None,
        graph_source: GraphSource | None = None,
        projection_registry_override=None,
        **kwargs,
    ):
        super().__init__(**kwargs)
        self._log_file_handler: logging.Handler | None = None
        self._log_file_level: str | None = None
        self._last_detail_target: tuple[int, int] | None = None
        self._pending_detail_target: tuple[int, int] | None = None
        self.detail_lock_entry_id: Optional[str] = None
        self._configure_textual_log_file()
        self.in_lobby = log_path is None and snapshot_path is None and graph_source is None
        if graph_source is None and not self.in_lobby and log_path is not None and snapshot_path is not None:
            raise ValueError("provide only one of log_path or snapshot_path")
        self.log_path = log_path
        self.snapshot_path = snapshot_path
        self.bundle_path = bundle_path
        self.workspace_context: WorkspaceContext | None = (
            resolve_workspace_context(log_path) if log_path is not None else None
        )
        base_source: GraphSource | None = None
        if graph_source is not None:
            base_source = graph_source
        elif log_path is not None:
            base_source = LogSource(log_path)
        elif snapshot_path is not None:
            base_source = SnapshotSource(snapshot_path)
        if base_source is None:
            self.graph_source = _LobbySource()
        elif bundle_path is not None:
            self.graph_source = BundleSource(bundle_path, base_source)
        else:
            self.graph_source = base_source
        self.frame = GraphFrame(BackboneGraph(), 0, None, None, "static", "(unset)")
        self.tree_model = TreeModel([])
        self.selected_entry_id = None
        self.last_mtime = None
        self.entry_nodes = {}
        self.projection_registry = projection_registry_override or projection_registry
        self.projection_name = self.projection_registry.default_name()
        self.active_projection = self.projection_registry.get(self.projection_name)
        self.show_uuid_suffix = False
        self.help_visible = False
        self.filters_visible = False
        self.edit_visible = False
        self.palette_visible = False
        self.last_focus = None
        self.focus_state = FocusState(["tree", "detail"])
        self.filter_state = None
        self.lobby_provider = lobby_provider or _DefaultLobbyProvider()
        self.view_graph = BackboneGraph()
        self.document_sources = self._normalize_document_sources(document_sources)
        self.lobby_documents = {}
        self.lobby_items = self._build_lobby_entries()
        self.document_text = None
        self.doc_title = None
        self.current_doc_path = None
        self.doc_cache = {}
        self.pending_structure = False
        self.last_detail_entry_id = None
        self.last_detail_projection = self.projection_name
        self.document_guard_active = False
        # Porcelain trust boundary defaults.
        self._allowed_actors: list[str] | None = None
        self._allowed_tools: list[str] | None = None
        self._quarantine_path: Path | None = None
        self._porcelain_actor = os.environ.get("RHTUI_PORCELAIN_ACTOR", "tui")
        self._porcelain_tool = os.environ.get("RHTUI_PORCELAIN_TOOL", "tui")
        self._porcelain_version = os.environ.get("RHTUI_PORCELAIN_VERSION", "0.1.0")
        self._last_porcelain_request: tuple[object, ...] | None = None
        self.recompute_gate: RecomputeGate | None = None
        self.reload_channel_path: Path | None = None
        debounce_ms_env = os.environ.get("RHTUI_RECOMPUTE_DEBOUNCE_MS")
        self.recompute_debounce_ms = int(debounce_ms_env) if debounce_ms_env and debounce_ms_env.isdigit() else 0
        allowed_actors_env = os.environ.get("RHTUI_ALLOWED_ACTORS")
        allowed_tools_env = os.environ.get("RHTUI_ALLOWED_TOOLS")
        quarantine_env = os.environ.get("RHTUI_QUARANTINE_PATH")
        if allowed_actors_env:
            self._allowed_actors = [actor.strip() for actor in allowed_actors_env.split(",") if actor.strip()]
        if allowed_tools_env:
            self._allowed_tools = [tool.strip() for tool in allowed_tools_env.split(",") if tool.strip()]
        if quarantine_env:
            try:
                self._quarantine_path = Path(quarantine_env)
            except Exception:
                self._quarantine_path = None
        level = os.environ.get("RHTUI_LOG_LEVEL", "WARNING").upper()
        trace_path = os.environ.get("RHTUI_TRACE_PATH")
        trace_level = os.environ.get("RHTUI_TRACE_LEVEL", "INFO").upper()
        trace_include_bodies = os.environ.get("RHTUI_TRACE_INCLUDE_BODIES", "").lower() in {"1", "true", "yes", "on"}
        if log_path is not None:
            channel_env = os.environ.get("RHTUI_RELOAD_CHANNEL")
            if channel_env:
                try:
                    self.reload_channel_path = Path(channel_env)
                except Exception:
                    self.reload_channel_path = None
            self.recompute_gate = RecomputeGate(
                log_path,
                debounce_ms=self.recompute_debounce_ms,
                on_reload=self._on_reload_signal,
                reload_channel=self.reload_channel_path,
            )
        # Use Textual's logger (self.log) and a child for TUI-specific debug.
        try:
            self.tui_log = self.log.getChild("nav")
        except Exception:
            self.tui_log = logging.getLogger("rhizome_tui.nav")
        if self._log_file_handler and self._log_file_handler not in self.tui_log.handlers:
            self.tui_log.addHandler(self._log_file_handler)
        try:
            self.tui_log.setLevel(level)
        except Exception:
            self.tui_log.setLevel(logging.WARNING)
        # Optional structured trace logger for session replay.
        self.trace_logger: Optional[logging.Logger] = None
        self.trace_include_bodies = trace_include_bodies
        if trace_path:
            try:
                Path(trace_path).parent.mkdir(parents=True, exist_ok=True)
            except Exception:
                pass
            self.trace_logger = logging.getLogger("rhizome_tui.nav.trace")
            self.trace_logger.setLevel(trace_level)
            handler_exists = False
            for handler in list(self.trace_logger.handlers):
                if isinstance(handler, logging.FileHandler) and getattr(handler, "baseFilename", None) == os.fspath(trace_path):
                    handler_exists = True
                else:
                    # Drop unrelated handlers to avoid stale paths.
                    self.trace_logger.removeHandler(handler)
            if not handler_exists:
                handler = logging.FileHandler(trace_path)
                handler.setFormatter(logging.Formatter("%(message)s"))
                self.trace_logger.addHandler(handler)
            self.trace_logger.propagate = False
        self.palette_commands = [
            ("Promote section to H2", "promote_heading"),
            ("Move section after Current Architecture", "move_heading_after"),
            ("Return to lobby", "return_to_lobby"),
        ]

    def _stable_focus_target(self) -> Widget:
        """Return a safe focus target that is not an overlay."""

        if getattr(self, "focused", None) in {getattr(self, "help_widget", None), getattr(self, "filter_overlay_widget", None), getattr(self, "edit_overlay_widget", None)}:
            return self.tree_widget
        return getattr(self, "focused", None) or self.tree_widget

    def compose(self) -> ComposeResult:
        with Container(id="main"):
            with Container(id="tree-pane"):
                yield DocumentTitle("", id="tree-title")
                yield DocumentTree("Nodes", id="tree")
            yield TextArea("", id="detail", read_only=True, show_cursor=False)
        yield Static("", id="status")
        yield Static("", id="help-overlay", classes="hidden")
        yield Static("", id="filter-overlay", classes="hidden")
        yield Static("", id="palette-overlay", classes="hidden")
        with Static("", id="edit-overlay", classes="hidden"):
            yield Static("Edit chunk (preview/apply with x/X)", id="edit-title")
            yield Static("Text (empty = keep):", id="edit-text-label")
            yield EditInput(placeholder="New text (leave empty to keep)", id="edit-text-input")
            yield Static("Role kind (empty = keep):", id="edit-role-label")
            yield EditInput(placeholder="Role kind (e.g., section, callout)", id="edit-role-input")

    async def on_mount(self) -> None:
        self.tree_widget = self.query_one("#tree", Tree)
        self.tree_title_widget = self.query_one("#tree-title", DocumentTitle)
        self.detail_widget = self.query_one("#detail", TextArea)
        self.status_widget = self.query_one("#status", Static)
        self.help_widget = self.query_one("#help-overlay", Static)
        self.filter_overlay_widget = self.query_one("#filter-overlay", Static)
        self.palette_overlay_widget = self.query_one("#palette-overlay", Static)
        self.edit_overlay_widget = self.query_one("#edit-overlay", Static)
        self.edit_text_input = self.query_one("#edit-text-input", Input)
        self.edit_role_input = self.query_one("#edit-role-input", Input)
        self._render_edit_overlay()
        self.tree_widget.show_root = False
        self.set_interval(1.0, self._periodic_refresh)
        self._refresh_graph(force=True)
        self.tree_widget.focus()

    def _render_edit_overlay(self) -> None:
        target = "(none)"
        chunk = self._current_chunk()
        if chunk:
            target = f"{chunk.chunk_id} [{chunk.start}-{chunk.end}]"
        status_line = ""
        if self.frame.error:
            status_line = f"Error: {self.frame.error}"
        elif getattr(self.frame, "snapshot_id", None):
            status_line = f"Snapshot: {self.frame.snapshot_id}"
        lines = [
            f"Target: {target}",
            f"Text: {self.edit_text_input.value or '(keep)'}",
            f"Role kind: {self.edit_role_input.value or '(keep)'}",
        ]
        if status_line:
            lines.append(status_line)
        # Update only the overlay content (the inputs are real widgets).
        self.edit_overlay_widget.update("\n".join(lines))

    def _periodic_refresh(self) -> None:
        # Skip background refresh while in document view; no external source changes to poll.
        if self.document_text is not None:
            return
        self._poll_reload_channel()
        self._refresh_graph()

    def _refresh_graph(self, *, force: bool = False) -> None:
        if self.in_lobby:
            self.lobby_items = self._build_lobby_entries()
            self.tree_model = TreeModel(roots=self.lobby_items)
            self._rebuild_tree()
            self.status_widget.update("Workspace lobby")
            return
        if self.document_text is not None:
            # Static document view; update projection/focus but keep tree/content.
            try:
                self.active_projection = self.projection_registry.get(self.projection_name)
            except KeyError:
                names = getattr(self.projection_registry, "names", lambda: [])()
                fallback = names[0] if names else self.projection_name
                self.projection_name = fallback
                self.active_projection = self.projection_registry.get(fallback)
            if self.document_guard_active:
                try:
                    if "identity" in self.projection_registry.names():
                        self.projection_name = "identity"
                        self.active_projection = self.projection_registry.get("identity")
                except Exception:
                    pass
            self.filter_state = None
            self._update_detail_from_selection()
            return
        mtime = self._source_mtime()
        if not force and self.last_mtime == mtime:
            return
        self.last_mtime = mtime
        self.frame = self.graph_source.load()
        self.active_projection = self.projection_registry.get(self.projection_name)
        self.filter_state = self._build_filter_state()
        self.view_graph = self._filtered_graph()
        self.tree_model = self.active_projection.render_tree(self.view_graph)
        self._rebuild_tree()
        self._update_status()
        self._update_detail_from_selection()
        self._update_filters_overlay()
        self._update_filters_overlay()

    def _source_path(self) -> Path | None:
        if isinstance(self.graph_source, (LogSource, SnapshotSource)):
            return self.graph_source.path
        return None

    def _source_mtime(self) -> Optional[float]:
        return self.graph_source.mtime()

    def _source_label(self) -> str:
        return self.graph_source.label()

    def _rebuild_tree(self) -> None:
        root = self.tree_widget.root
        root.remove_children()
        if self.in_lobby:
            root.label = "Workspace lobby"
        elif self.doc_title:
            root.label = self.doc_title
        else:
            root.label = "Nodes"
        title_text = self.doc_title or ("Workspace lobby" if self.in_lobby else "Nodes")
        self.tree_title_widget.update(title_text)
        self.entry_nodes.clear()
        for entry in self.tree_model.roots:
            self._add_tree_entry(root, entry)
        root.expand()
        first_node = self._first_tree_entry_node()
        if first_node:
            self._move_cursor(first_node)
        self._select_entry(self.selected_entry_id or self._first_entry_id())

    def _entry_label(self, entry: TreeEntry) -> str:
        label = entry.label
        if self.show_uuid_suffix and entry.node_id:
            label = f"{label} [{entry.node_id[-8:]}]"
        return label

    def _add_tree_entry(self, parent: TreeNode, entry: TreeEntry) -> None:
        node = parent.add(self._entry_label(entry))
        node.data = entry
        if not entry.children:
            node.allow_expand = False
        self.entry_nodes[entry.entry_id] = node
        for child in entry.children:
            self._add_tree_entry(node, child)
        if entry.children:
            node.expand()

    def _set_all_nodes_expanded(self, expand: bool) -> None:
        if expand:
            self.tree_widget.root.expand()
        else:
            self.tree_widget.root.collapse()
        for node in self.entry_nodes.values():
            if expand:
                node.expand()
            else:
                node.collapse()

    def action_expand_all(self) -> None:
        self._set_all_nodes_expanded(True)

    def action_collapse_all(self) -> None:
        self._set_all_nodes_expanded(False)

    def action_focus_tree(self) -> None:
        self._persist_detail_text()
        self.tree_widget.focus()
        self.focus_state.focus("tree")
        self._trace("focus", target="tree", entry=self.selected_entry_id, projection=self.projection_name)

    def action_focus_detail(self) -> None:
        if not self.in_lobby and self.document_text is not None:
            self.detail_widget.read_only = False
        self.detail_widget.focus()
        self.focus_state.focus("detail")
        self._trace("focus", target="detail", entry=self.selected_entry_id, projection=self.projection_name)

    def focus_first_tree_entry(self) -> None:
        """Focus tree and move cursor to the first heading."""

        self.detail_lock_entry_id = None
        first = self._first_tree_entry_node()
        if first:
            self.tree_widget.focus()
            self._move_cursor(first)
            self._trace("focus_first_entry", entry=getattr(first.data, "entry_id", None), projection=self.projection_name)

    def focus_title_if_first_row(self) -> bool:
        """Focus the title widget when the tree cursor is on the first entry."""

        if not getattr(self, "tree_title_widget", None):
            return False
        first = self._first_tree_entry_node()
        if not first:
            return False
        current = self.tree_widget.cursor_node
        if current is None:
            # No selection yet; treat as top and move focus to title.
            self.tree_title_widget.focus()
            return True
        # Only allow bounce when cursor is at the first root-level entry.
        if current.parent is not self.tree_widget.root:
            return False
        prev_sibling = current.previous_sibling
        while prev_sibling and not isinstance(getattr(prev_sibling, "data", None), TreeEntry):
            prev_sibling = prev_sibling.previous_sibling
        if current is first or prev_sibling is None:
            self.tree_title_widget.focus()
            return True
        return False

    def _title_entry_id(self) -> Optional[str]:
        if not self.doc_title:
            return None
        return f"heading:{self.doc_title}"

    def _title_heading_row(self) -> int:
        """Return the row number of the H1 (or 0 if not found)."""

        if not self.document_text:
            return 0
        for idx, line in enumerate(self.document_text.splitlines()):
            if re.match(r"^#\s+.+", line):
                return idx
        return 0

    def activate_title_detail(self) -> None:
        """Render the document title section in the detail view."""

        if self.document_text is None:
            return
        entry_id = self._title_entry_id()
        self.detail_lock_entry_id = entry_id
        self._set_detail_text(self.document_text)
        if entry_id:
            self.last_detail_entry_id = entry_id
        self.last_detail_projection = self.projection_name
        self._pending_detail_target = (self._title_heading_row(), 0)
        self._schedule_detail_target_apply()
        self._trace(
            "activate_title",
            entry=entry_id,
            target=self._pending_detail_target,
            projection=self.projection_name,
            focus=getattr(self.focus_state, "current", None),
        )
        try:
            self.detail_widget.focus()
            self.focus_state.focus("detail")
        except Exception:
            pass

    def action_cycle_focus(self) -> None:
        self.focus_state.cycle()
        target = self.focus_state.current
        if target == "detail":
            self.detail_widget.focus()
        else:
            self.tree_widget.focus()

    def _toggle_filter_by_index(self, index: int) -> None:
        if not self.filter_state:
            return
        descriptors = self.filter_state.descriptors()
        if index >= len(descriptors):
            return
        name = descriptors[index]["name"]
        self.filter_state.toggle(name)  # type: ignore[arg-type]
        self._refresh_graph(force=True)
        self._update_filters_overlay()
        self._update_filters_overlay()

    def action_toggle_filter_1(self) -> None:
        self._toggle_filter_by_index(0)

    def action_toggle_filter_2(self) -> None:
        self._toggle_filter_by_index(1)

    def action_toggle_filter_3(self) -> None:
        self._toggle_filter_by_index(2)

    def action_toggle_filter_4(self) -> None:
        self._toggle_filter_by_index(3)

    def action_toggle_filter_5(self) -> None:
        self._toggle_filter_by_index(4)

    def action_toggle_filter_6(self) -> None:
        self._toggle_filter_by_index(5)

    def action_toggle_filter_7(self) -> None:
        self._toggle_filter_by_index(6)

    def action_toggle_filter_8(self) -> None:
        self._toggle_filter_by_index(7)

    def action_toggle_filter_9(self) -> None:
        self._toggle_filter_by_index(8)

    def action_toggle_uuid_suffix(self) -> None:
        self.show_uuid_suffix = not self.show_uuid_suffix
        self._rebuild_tree()

    def _first_entry_id(self) -> Optional[str]:
        if not self.tree_model.roots:
            return None
        return self.tree_model.roots[0].entry_id

    def _entries_with_title(self, entries: list[TreeEntry]) -> list[TreeEntry]:
        """Return tree entries plus a synthetic title heading for graph/detail."""

        if not self.doc_title:
            return entries
        title_id = f"heading:{self.doc_title}"
        if any(entry.entry_id == title_id for entry in entries):
            return entries
        title_entry = TreeEntry(entry_id=title_id, label=self.doc_title, node_id=title_id, children=[])
        return [title_entry, *entries]

    def _first_tree_entry_node(self) -> TreeNode | None:
        for node in self.tree_widget.root.children:
            if isinstance(getattr(node, "data", None), TreeEntry):
                return node
        return None

    def _move_cursor(self, node: TreeNode) -> None:
        try:
            self.tree_widget.move_cursor(node)
        except Exception:
            self.tree_widget.select_node(node)

    def _select_entry(self, entry_id: Optional[str]) -> None:
        if entry_id and entry_id in self.entry_nodes:
            node = self.entry_nodes[entry_id]
        elif self.entry_nodes:
            node = next(iter(self.entry_nodes.values()))
        else:
            node = self.tree_widget.root
        if node is None:
            return
        self._move_cursor(node)
        self.selected_entry_id = node.data.entry_id if node.data else None
        self._update_detail_from_selection()

    def _update_detail_from_selection(self) -> None:
        self._update_detail_from_node(self.tree_widget.cursor_node)

    def _update_detail_from_node(self, node: TreeNode | None) -> None:
        entry = getattr(node, "data", None) if node is not None else None
        text = "(no nodes)"
        if self.document_text is not None:
            # Keep user edits/caret stable while focused.
            if self.detail_widget.has_focus:
                return
            if self.detail_lock_entry_id and isinstance(entry, TreeEntry) and entry.entry_id != self.detail_lock_entry_id:
                return
            text = self.document_text
            rendered_used = False
            if (
                isinstance(entry, TreeEntry)
                and entry.node_id
                and self.detail_lock_entry_id != entry.entry_id
                and getattr(self.active_projection, "name", None) != "identity"
            ):
                rendered = self._render_detail(entry.node_id)
                if "not found" not in str(rendered):
                    text = rendered
                    rendered_used = True
            self._set_detail_text(text)
            if isinstance(entry, TreeEntry) and entry.node_id and not rendered_used:
                node_obj = self.view_graph.nodes.get(entry.node_id)
                hints = getattr(node_obj.meta, "projection_hints", {}) if node_obj and node_obj.meta else {}
                start = hints.get("start")
                target_row = self._line_for_heading(entry.label, text)
                if isinstance(start, int):
                    pos = self._offset_to_cursor(text, start)
                    self._pending_detail_target = pos
                    target_row = pos[0]
                if target_row is not None:
                    col = (self._pending_detail_target or (target_row, 0))[1]
                    self._pending_detail_target = (target_row, col or 0)
                if self._pending_detail_target and self._pending_detail_target != self._last_detail_target:
                    self._schedule_detail_target_apply()
            if isinstance(entry, TreeEntry):
                self.last_detail_entry_id = entry.entry_id
            self.last_detail_projection = self.projection_name
            return
        if isinstance(entry, TreeEntry):
            if entry.node_id:
                text = self._render_detail(entry.node_id)
            else:
                text = entry.label
        self._set_detail_text(text)

    def _render_detail(self, node_id: str) -> str:
        detail = self.active_projection.render_detail(node_id, self.view_graph)
        if isinstance(detail, DetailDocument):
            return detail.render_text()
        if isinstance(detail, DetailSection):
            return DetailDocument(sections=[detail]).render_text()
        if isinstance(detail, str):
            return detail
        return str(detail)

    def _graph_for_filters(self) -> BackboneGraph:
        return self.frame.graph

    def _filtered_graph(self) -> BackboneGraph:
        if not self.filter_state:
            return self.frame.graph
        nodes = {node.id: node for node in self.filter_state.apply(self.frame.graph)}
        if len(nodes) == len(self.frame.graph.nodes):
            return self.frame.graph
        filtered = BackboneGraph()
        filtered.nodes = dict(nodes)
        # Copy node/edge metadata for retained nodes.
        for node_id in nodes:
            event_id = self.frame.graph.node_event_ids.get(node_id)
            if event_id:
                filtered.node_event_ids[node_id] = event_id
                location = self.frame.graph.event_locations.get(event_id)
                if location:
                    filtered.event_locations[event_id] = location
        for edge in self.frame.graph.edges.values():
            if edge.from_id not in nodes or edge.to_id not in nodes:
                continue
            filtered.edges[edge.id] = edge
            event_id = self.frame.graph.edge_event_ids.get(edge.id)
            if event_id:
                filtered.edge_event_ids[edge.id] = event_id
                location = self.frame.graph.event_locations.get(event_id)
                if location:
                    filtered.event_locations[event_id] = location
        return filtered

    def _build_filter_state(self) -> Optional[FilterState]:
        previous_active = set(self.filter_state.active_filters) if self.filter_state else set()
        filters = getattr(self.active_projection, "filters", None)
        if filters is None:
            return None
        try:
            state = filters(self.frame.graph)  # type: ignore[operator]
        except TypeError:
            return None
        for name in previous_active:
            try:
                if name not in state.active_filters:
                    state.toggle(name)
            except KeyError:
                continue
        return state

    def _set_detail_text(self, text: str) -> None:
        self.detail_widget.text = text
        self.detail_widget.refresh()

    def _trace(self, kind: str, **payload: object) -> None:
        """Emit a structured trace event if tracing is enabled.

        Redacts document bodies unless explicitly enabled via env.
        """

        if not self.trace_logger:
            return
        if not self.trace_include_bodies and "body" in payload:
            payload = {**payload}
            payload.pop("body", None)
        payload.setdefault("ts", datetime.now(timezone.utc).isoformat())
        payload.setdefault("kind", kind)
        try:
            self.trace_logger.info(json.dumps(payload, default=str))
        except Exception:
            pass

    def _apply_pending_detail_target(self, *, clear: bool = True) -> None:
        """Apply any queued caret/scroll target after the UI refreshes."""

        target = self._pending_detail_target
        if not target:
            return
        row, col = target
        try:
            # Textual TextArea uses cursor_location (row, col).
            self.detail_widget.cursor_location = (row, col)
            try:
                self.detail_widget.scroll_cursor_visible(center=False, animate=False)
            except Exception:
                self.detail_widget.scroll_home()
            self.tui_log.debug(
                "apply_detail_target row=%s col=%s caret_after=%s",
                row,
                col,
                getattr(self.detail_widget, "cursor_location", None),
            )
            self._trace(
                "detail_target_apply",
                row=row,
                col=col,
                caret=getattr(self.detail_widget, "cursor_location", None),
                entry=self.selected_entry_id,
                projection=self.projection_name,
                focus=getattr(self.focus_state, "current", None),
            )
        except Exception as exc:
            self.tui_log.debug("apply_detail_target_failed row=%s col=%s err=%s", row, col, exc)
            self._trace(
                "detail_target_apply_error",
                row=row,
                col=col,
                entry=self.selected_entry_id,
                projection=self.projection_name,
                error=str(exc),
            )
        if clear:
            self._pending_detail_target = None
        self._last_detail_target = target

    def _schedule_detail_target_apply(self) -> None:
        """Schedule application of a queued caret/scroll target."""

        if not self._pending_detail_target:
            return
        row, col = self._pending_detail_target
        if self._last_detail_target == self._pending_detail_target:
            self._pending_detail_target = None
            return
        self.tui_log.debug("schedule_detail_target row=%s col=%s", row, col)
        self._trace(
            "detail_target_schedule",
            row=row,
            col=col,
            entry=self.selected_entry_id,
            projection=self.projection_name,
            focus=getattr(self.focus_state, "current", None),
        )
        try:
            self.call_after_refresh(self._apply_pending_detail_target)
        except Exception:
            pass

    def _update_status(self) -> None:
        status = self._build_status_line()
        self.status_widget.update(status)

    def _build_status_line(self) -> str:
        last = "(no events)"
        if self.frame.last_event:
            evt = self.frame.last_event
            last = f"{evt.type} {evt.id[:8]} {evt.ts}"
        porcelain_status = ""
        if getattr(self.frame, "snapshot_id", None):
            porcelain_status = "ok"
        if self.frame.error:
            porcelain_status = f"error: {self.frame.error}"
        error_part = f" | porcelain: {porcelain_status}" if porcelain_status else ""
        instr = (
            "q=quit ↑↓/←→ nav space toggle r reload p cycle"
            " e expand_all c collapse_all t tree d detail u uuid"
        )
        projection_label = self.active_projection.label if self.active_projection else self.projection_name
        filters_label = "none"
        if self.filter_state:
            active = [desc["label"] for desc in self.filter_state.descriptors() if desc["active"]]
            filters_label = ", ".join(active) if active else "none"
        mode_part = f"mode: {self.frame.mode}"
        if self.frame.mode == "live" and self.frame.refreshed_at:
            mode_part += f" (refreshed {self.frame.refreshed_at:.0f})"
        snapshot_part = ""
        if getattr(self.frame, "snapshot_id", None):
            snapshot_part = f" | snapshot: {self.frame.snapshot_id}"
        return (
            f"source: {self._source_label()} | {mode_part} | projection: {projection_label} | events: {self.frame.event_count} | last: {last}"
            f"{snapshot_part}{error_part} | filters: {filters_label} | {instr}"
        )

    def _on_reload_signal(self, signal: dict[str, object]) -> None:
        """Handle reload signals from the recompute gate."""

        snapshot_id = signal.get("snapshot_id")
        if snapshot_id:
            self.frame.snapshot_id = snapshot_id  # type: ignore[assignment]
        if signal.get("preview"):
            self._update_status()
            return
        try:
            self._refresh_graph(force=True)
        except Exception:
            pass
        self._update_status()

    def _poll_reload_channel(self) -> None:
        """Poll reload channel for external snapshot reload signals."""

        if not self.reload_channel_path or not self.reload_channel_path.exists():
            return
        try:
            lines = self.reload_channel_path.read_text(encoding="utf-8").splitlines()
        except Exception:
            return
        if not lines:
            return
        last = lines[-1]
        try:
            signal = json.loads(last)
        except Exception:
            return
        if not isinstance(signal, dict):
            return
        snapshot_id = signal.get("snapshot_id")
        if snapshot_id and snapshot_id != getattr(self.frame, "snapshot_id", None):
            self.frame.snapshot_id = snapshot_id  # type: ignore[assignment]
            try:
                self._refresh_graph(force=True)
            except Exception:
                pass
            self._update_status()

    def _build_help_text(self) -> str:
        sections = [
            (
                "Navigation",
                [
                    ("↑/↓/←/→", "Move cursor"),
                    ("space", "Toggle branch"),
                    ("E / c", "Expand all / collapse all"),
                ],
            ),
            (
                "Focus & detail",
                [
                    ("t / d", "Focus tree / detail"),
                    ("tab", "Cycle focus"),
                    ("u", "Toggle UUID suffix"),
                ],
            ),
            (
                "Filters",
                [
                    ("f", "Show filters overlay"),
                    ("1-9", "Toggle filters (while overlay open)"),
                ],
            ),
            (
                "Projections",
                [
                    ("p", "Cycle projections"),
                ],
            ),
            (
                "Overlays & exit",
                [
                    ("?", "Toggle this help"),
                    ("escape", "Close help"),
                    ("r", "Refresh source"),
                    ("q", "Quit"),
                ],
            ),
        ]

        lines = ["Keybindings:"]
        for title, bindings in sections:
            lines.append("")
            lines.append(f"{title}:")
            max_key_width = max(len(key) for key, _ in bindings)
            for key, description in bindings:
                padded_key = key.ljust(max_key_width)
                lines.append(f"  {padded_key} — {description}")
        lines.append("")
        lens_help = getattr(self.active_projection, "help", None)
        if callable(lens_help):
            extra = lens_help()
            if extra:
                lines.append("Lens notes:")
                for note in extra:
                    lines.append(f"  - {note}")
                lines.append("")
        lines.append("Tip: filters overlay groups lens-provided filters; tab cycles focus between tree/detail/overlays.")
        return "\n".join(lines)

    def _render_filter_lines(self) -> str:
        if not self.filter_state:
            return "No filters available."
        lines = ["Filters (press 1-9 to toggle):"]
        current_group: Optional[str] = None
        for idx, desc in enumerate(self.filter_state.descriptors(), start=1):
            if desc.get("group") != current_group:
                current_group = desc.get("group")
                if current_group:
                    lines.append(f"[{current_group}]")
            marker = "[x]" if desc["active"] else "[ ]"
            label = desc["label"]
            lines.append(f"{idx}. {marker} {label}")
        return "\n".join(lines)

    def _update_filters_overlay(self) -> None:
        if not self.filters_visible:
            return
        self.filter_overlay_widget.update(self._render_filter_lines())

    def _render_palette_overlay(self) -> None:
        lines = ["Command palette:"]
        for idx, (label, _) in enumerate(self.palette_commands, start=1):
            lines.append(f"{idx}. {label}")
        self.palette_overlay_widget.update("\n".join(lines))

    async def on_tree_node_selected(self, event: Tree.NodeSelected) -> None:
        self._persist_detail_text()
        self.detail_lock_entry_id = None
        entry = getattr(event.node, "data", None)
        if isinstance(entry, TreeEntry):
            self.selected_entry_id = entry.entry_id
            self._trace(
                "tree_selected",
                entry=entry.entry_id,
                node_id=entry.node_id,
                projection=self.projection_name,
                focus=getattr(self.focus_state, "current", None),
            )
            self._update_detail_from_node(event.node)

    async def on_tree_node_highlighted(self, event: Tree.NodeHighlighted) -> None:
        self._persist_detail_text()
        self.detail_lock_entry_id = None
        entry = getattr(event.node, "data", None)
        if isinstance(entry, TreeEntry):
            self._trace(
                "tree_highlighted",
                entry=entry.entry_id,
                node_id=entry.node_id,
                projection=self.projection_name,
                focus=getattr(self.focus_state, "current", None),
            )
        self._update_detail_from_node(event.node)

    def action_refresh(self) -> None:
        self._refresh_graph(force=True)

    def action_cycle_projection(self) -> None:
        if self.document_text is not None:
            return
        self.projection_name = self.projection_registry.next_projection(self.projection_name)
        self._trace(
            "cycle_projection",
            projection=self.projection_name,
            focus=getattr(self.focus_state, "current", None),
        )
        self._refresh_graph(force=True)

    def action_toggle_node(self) -> None:
        node = self.tree_widget.cursor_node
        if node and node.allow_expand:
            node.toggle()

    def action_toggle_help(self) -> None:
        self.help_visible = not self.help_visible
        if self.help_visible:
            self.help_widget.update(self._build_help_text())
            self.help_widget.remove_class("hidden")
            self.last_focus = self._stable_focus_target()
            self.help_widget.focus()
        else:
            self.help_widget.add_class("hidden")
            focus_target = self.last_focus or self.tree_widget
            focus_target.focus()

    def action_toggle_filters_overlay(self) -> None:
        if self.filter_state is None:
            return
        self.filters_visible = not self.filters_visible
        self._trace(
            "toggle_filters",
            visible=self.filters_visible,
            active=getattr(self.filter_state, "active_filters", None) if self.filter_state else None,
        )
        if self.filters_visible:
            self._update_filters_overlay()
            self.filter_overlay_widget.remove_class("hidden")
            self.last_focus = self._stable_focus_target()
            self.filter_overlay_widget.focus()
        else:
            self.filter_overlay_widget.add_class("hidden")
            focus_target = self.last_focus or self.tree_widget
            focus_target.focus()

    def action_open_selection(self) -> None:
        """Open lobby item or focus detail for the selected heading."""

        node = self.tree_widget.cursor_node
        entry = getattr(node, "data", None)
        if self.in_lobby:
            if not isinstance(entry, TreeEntry):
                return
            lobby_entry = self.lobby_documents.get(entry.entry_id)
            if lobby_entry:
                self._trace("open_lobby_item", entry=entry.entry_id, node_id=entry.node_id)
                self._open_document(lobby_entry)
            return
        if self.document_text is not None and isinstance(entry, TreeEntry):
            # Focus detail and move caret to heading start.
            self.action_focus_detail()
            node_obj = self.view_graph.nodes.get(entry.node_id) if entry.node_id else None
            hints = getattr(node_obj.meta, "projection_hints", {}) if node_obj and node_obj.meta else {}
            start = hints.get("start")
            target_row = self._line_for_heading(entry.label, self.detail_widget.text)
            if isinstance(start, int):
                pos = self._offset_to_cursor(self.detail_widget.text, start)
                self._pending_detail_target = pos
                target_row = pos[0]
            if target_row is not None:
                col = (self._pending_detail_target or (target_row, 0))[1]
                self._pending_detail_target = (target_row, col or 0)
            if self._pending_detail_target and self._pending_detail_target != self._last_detail_target:
                self._schedule_detail_target_apply()
            self._trace(
                "open_selection",
                entry=entry.entry_id,
                node_id=entry.node_id,
                target_row=target_row,
                projection=self.projection_name,
                focus=getattr(self.focus_state, "current", None),
            )
            self.tui_log.debug(
                "enter_focus_detail entry=%s node_id=%s start=%s target_row=%s caret=%s",
                entry.entry_id,
                entry.node_id,
                start,
                target_row,
                getattr(self.detail_widget, "cursor_position", None),
            )

    def _current_chunk(self) -> Optional[Chunk]:
        """Pick a chunk based on the selected tree entry (best-effort)."""

        entry = self.tree_widget.cursor_node.data if self.tree_widget and self.tree_widget.cursor_node else None
        if self.document_text is not None and self.current_doc_path is not None:
            doc_identity = self.current_doc_path.as_posix()
            projection_origin = "markdown"
        else:
            doc_identity = getattr(self.active_projection, "doc_identity", None) or "sample.md"
            projection_origin = getattr(self.active_projection, "projection_origin", None) or "markdown"
        doc_key = (doc_identity, projection_origin)
        chunks = self.frame.graph.chunks_by_doc.get(doc_key, [])
        if not chunks:
            return None
        # If the entry carries a node_id, try to pick a chunk whose span covers that node's projection hint if present.
        if isinstance(entry, TreeEntry) and entry.node_id:
            node = self.frame.graph.nodes.get(entry.node_id)
            if node and node.meta:
                hints = getattr(node.meta, "projection_hints", None)
                if isinstance(hints, dict):
                    start = hints.get("start")
                    end = hints.get("end")
                    if isinstance(start, int) and isinstance(end, int):
                        for chunk in chunks:
                            if chunk.start <= start and chunk.end >= end:
                                return chunk
        return chunks[0]

    def _gather_edit_inputs(self, chunk: Chunk) -> tuple[str, dict[str, object]]:
        """Return new_text and semantic_role from overlay inputs (fallback to current)."""

        new_text = self.edit_text_input.value or chunk.text
        new_role_kind = self.edit_role_input.value or (chunk.semantic_role or {}).get("kind") or "section"
        semantic_role = {"kind": new_role_kind, "scope": (chunk.semantic_role or {}).get("scope", "markdown")}
        return new_text, semantic_role

    def _persist_detail_text(self) -> None:
        """Persist edits in the detail view into document_text and rebuild headings."""

        if self.document_text is None:
            return
        current = self.detail_widget.text
        if current == self.document_text:
            return
        self.pending_structure = True
        self.document_text = current
        heading_entries = self._parse_markdown_headings(self.document_text)
        self.tree_model = TreeModel(roots=heading_entries)
        graph_entries = self._entries_with_title(heading_entries)
        doc_identity = self.current_doc_path.as_posix() if self.current_doc_path else "document"
        self.view_graph = self._build_document_graph(graph_entries, doc_identity)
        self._rebuild_tree()
        self.pending_structure = False

    async def on_event(self, event: events.Event) -> None:  # type: ignore[override]
        """Handle palette digit keys before default processing."""

        if self.palette_visible and isinstance(event, events.Key):
            if event.key == "escape":
                self.action_toggle_palette()
                event.stop()
                return
            if event.key.isdigit() and event.key != "0":
                idx = int(event.key) - 1
                self.action_execute_palette_command(idx)
                event.stop()
                return
        if isinstance(event, events.Key) and event.key == "escape" and self.detail_widget.has_focus:
            self.action_focus_tree()
            event.stop()
            return
        await super().on_event(event)

    def action_toggle_edit_overlay(self) -> None:
        self.edit_visible = not getattr(self, "edit_visible", False)
        if self.edit_visible:
            self.edit_overlay_widget.remove_class("hidden")
            self.last_focus = self._stable_focus_target()
            try:
                self.edit_text_input.focus()
            except Exception:
                self.edit_overlay_widget.focus()
        else:
            self.edit_overlay_widget.add_class("hidden")
            (self.last_focus or self.tree_widget).focus()
        self._render_edit_overlay()

    def action_close_overlays(self) -> None:
        """Close any visible overlay (edit > help > filters)."""

        if getattr(self, "palette_visible", False):
            self.action_toggle_palette()
            return
        if getattr(self, "edit_visible", False):
            self.action_toggle_edit_overlay()
            return
        if self.help_visible:
            self.action_toggle_help()
            return
        if self.filters_visible:
            self.action_toggle_filters_overlay()
            return
        if (
            getattr(self, "tree_title_widget", None)
            and self.tree_title_widget.has_focus
            and not self.detail_widget.has_focus
        ):
            self.action_return_to_lobby()

    def action_return_to_lobby(self) -> None:
        """Return to the lobby from the document title."""

        if self.in_lobby:
            return
        self._trace("return_to_lobby", doc=self.current_doc_path.as_posix() if self.current_doc_path else None)
        self._return_to_lobby()
        self.tree_widget.focus()

    def _open_document(self, doc: LobbyDocument) -> None:
        """Load a markdown document into the viewer."""

        self.in_lobby = False
        path = doc.path
        self.current_doc_path = path
        cache_key = path.as_posix()
        self.detail_lock_entry_id = None
        self.document_guard_active = True
        try:
            if "identity" in self.projection_registry.names():
                self.projection_name = "identity"
                self.active_projection = self.projection_registry.get("identity")
        except Exception:
            pass
        self._trace("open_document", doc=cache_key)
        if cache_key in self.doc_cache:
            text = self.doc_cache[cache_key]
        else:
            text = doc.text
            if text is None:
                text = "(missing document)"
                try:
                    text = path.read_text(encoding="utf-8")
                except Exception:
                    pass
        self.doc_title = doc.label or self._extract_title(text, path)
        self.document_text = text
        doc_identity = path.as_posix()
        bodies = self._section_bodies(self.document_text)
        preferred_spans = sorted([(start, end) for _, (_, start, end) in bodies.items()], key=lambda p: p[0])
        chunks = segment_text(
            self.document_text,
            doc_identity=doc_identity,
            projection_origin="markdown",
            preferred_spans=preferred_spans or None,
            preferred_reason={"reason_kind": "heading", "source": "tui", "rule_id": "heading-span"},
            preferred_role={"kind": "section", "scope": "markdown"},
        )
        self.frame.graph.chunks_by_doc[(doc_identity, "markdown")] = chunks
        heading_entries = self._parse_markdown_headings(text)
        self.tree_model = TreeModel(roots=heading_entries)
        graph_entries = self._entries_with_title(heading_entries)
        self.view_graph = self._build_document_graph(graph_entries, doc_identity, bodies=bodies)
        self.status_widget.update(f"source: {path} (lobby)")
        self._rebuild_tree()
        self.detail_widget.read_only = False
        self.detail_widget.text = text

    def _apply_edit(self, *, preview: bool) -> None:
        """Shared edit/apply helper to surface status/errors."""

        if not self.log_path:
            self.frame.error = "no log path configured"
            self._update_status()
            return
        if self.workspace_context and not self.workspace_context.in_jurisdiction:
            self.frame.error = f"refused: {self.workspace_context.reason.value}"
            self._update_status()
            return {"status": "refused", "reason": self.workspace_context.reason.value}
        chunk = self._current_chunk()
        if chunk is None:
            self.frame.error = "no chunk available for edit"
            self._update_status()
            return
        text, role = self._gather_edit_inputs(chunk)
        doc_identity = self.current_doc_path.as_posix() if self.current_doc_path else "document"
        projection_origin = getattr(self.active_projection, "projection_origin", None) or "markdown"
        request_key = (
            doc_identity,
            projection_origin,
            chunk.chunk_id,
            chunk.start,
            chunk.end,
            text,
            tuple(sorted(role.items())),
            preview,
        )
        if request_key == self._last_porcelain_request:
            self.frame.error = "edit unchanged (debounced)"
            self._update_status()
            return
        result = submit_edit(
            log_path=self.log_path,
            doc_identity=doc_identity,
            projection_origin=projection_origin,
            chunk_id=chunk.chunk_id,
            start=chunk.start,
            end=chunk.end,
            text=text,
            semantic_role=role,
            actor=self._porcelain_actor,
            tool=self._porcelain_tool,
            version=self._porcelain_version,
            preview=preview,
            quarantine=self._quarantine_path,
            allowed_actors=self._allowed_actors,
            allowed_tools=self._allowed_tools,
            gate=self.recompute_gate,
        )
        if result.get("status") == "ok":
            self.frame.error = None
            self.frame.snapshot_id = result.get("snapshot_id")
            self._last_porcelain_request = request_key
        else:
            self.frame.error = result.get("error") or "edit failed"
            self._last_porcelain_request = None
        self._update_status()
        return result

    def action_apply_edit(self) -> None:
        """Preview edit on current chunk using overlay inputs."""

        self._apply_edit(preview=True)

    def action_apply_edit_force(self) -> None:
        """Apply edit on current chunk using overlay inputs."""

        self._apply_edit(preview=False)

    def action_toggle_palette(self) -> None:
        """Toggle the command palette for document actions."""

        if self.in_lobby or self.document_text is None:
            return
        self.palette_visible = not self.palette_visible
        if self.palette_visible:
            self._render_palette_overlay()
            self.palette_overlay_widget.remove_class("hidden")
            self.last_focus = self._stable_focus_target()
            self.palette_overlay_widget.focus()
        else:
            self.palette_overlay_widget.add_class("hidden")
            focus_target = self.last_focus or self.tree_widget
            focus_target.focus()

    def action_execute_palette_command(self, index: int) -> None:
        """Execute a palette command by index."""

        if not getattr(self, "palette_visible", False):
            return
        if index < 0 or index >= len(self.palette_commands):
            return
        self._persist_detail_text()
        label, command = self.palette_commands[index]
        entry = self.tree_widget.cursor_node.data if self.tree_widget.cursor_node else None
        heading = entry.label if isinstance(entry, TreeEntry) else None
        if command == "promote_heading" and heading:
            self._cmd_promote_heading(heading)
        elif command == "move_heading_after" and heading:
            self._cmd_move_heading_after(heading, target="Current Architecture")
        elif command == "return_to_lobby":
            self._return_to_lobby()
        self.action_toggle_palette()

    def _cmd_promote_heading(self, heading_label: str) -> None:
        """Promote a heading by one level and rebuild the tree."""

        if not self.document_text:
            return
        self.pending_structure = True
        new_lines: list[str] = []
        changed = False
        for line in self.document_text.splitlines():
            match = re.match(r"^(#{2,6})\s+(.*)", line)
            if match and match.group(2).strip() == heading_label:
                hashes = match.group(1)
                new_level = max(2, len(hashes) - 1)
                new_line = f"{'#' * new_level} {heading_label}"
                new_lines.append(new_line)
                changed = True
            else:
                new_lines.append(line)
        if not changed:
            return
        self.document_text = "\n".join(new_lines)
        heading_entries = self._parse_markdown_headings(self.document_text)
        self.tree_model = TreeModel(roots=heading_entries)
        graph_entries = self._entries_with_title(heading_entries)
        doc_identity = self.current_doc_path.as_posix() if self.current_doc_path else "document"
        self.view_graph = self._build_document_graph(graph_entries, doc_identity)
        self._rebuild_tree()
        self._set_detail_text(self.document_text)
        self.pending_structure = False

    def _cmd_move_heading_after(self, heading_label: str, target: str) -> None:
        """Move a heading section (H2) after a target heading."""

        if not self.document_text:
            return
        self.pending_structure = True
        sections: list[tuple[str, list[str]]] = []
        current_label: Optional[str] = None
        current_lines: list[str] = []
        for line in self.document_text.splitlines():
            match = re.match(r"^(##)\s+(.*)", line)
            if match:
                if current_label is not None:
                    sections.append((current_label, current_lines))
                current_label = match.group(2).strip()
                current_lines = [line]
            else:
                current_lines.append(line)
        if current_label is not None:
            sections.append((current_label, current_lines))
        labels = [label for label, _ in sections]
        if heading_label not in labels or target not in labels:
            return
        if heading_label == target:
            return
        moving_index = labels.index(heading_label)
        target_index = labels.index(target)
        moving_section = sections.pop(moving_index)
        updated_labels = [label for label, _ in sections]
        if target not in updated_labels:
            return
        target_index = updated_labels.index(target)
        sections.insert(target_index + 1, moving_section)
        new_text = "\n".join("\n".join(lines) for _, lines in sections)
        self.document_text = new_text
        heading_entries = self._parse_markdown_headings(self.document_text)
        self.tree_model = TreeModel(roots=heading_entries)
        graph_entries = self._entries_with_title(heading_entries)
        doc_identity = self.current_doc_path.as_posix() if self.current_doc_path else "document"
        self.view_graph = self._build_document_graph(graph_entries, doc_identity)
        self._rebuild_tree()
        self._set_detail_text(self.document_text)
        self.pending_structure = False

    def _return_to_lobby(self) -> None:
        """Return to the lobby, keeping document edits cached."""

        if self.document_text is not None:
            key = self.current_doc_path.as_posix() if self.current_doc_path else None
            if key:
                self.doc_cache[key] = self.document_text
        self.pending_structure = False
        self.in_lobby = True
        self.current_doc_path = None
        self.document_text = None
        self.doc_title = None
        self.detail_lock_entry_id = None
        self.document_guard_active = False
        self.lobby_items = self._build_lobby_entries()
        self.tree_model = TreeModel(roots=self.lobby_items)
        self.detail_widget.read_only = True
        self.detail_widget.text = ""
        self.view_graph = self.frame.graph
        self._rebuild_tree()
        self.status_widget.update("Workspace lobby")
        self.tree_widget.focus()

    def _parse_markdown_headings(self, text: str) -> list[TreeEntry]:
        """Parse markdown headings into a nested TreeEntry list."""

        entries: list[TreeEntry] = []
        stack: list[tuple[int, TreeEntry]] = []
        base_level: Optional[int] = None

        for line in text.splitlines():
            match = re.match(r"^(#{1,6})\s+(.*)", line)
            if not match:
                continue
            level = len(match.group(1))
            if level == 1:
                base_level = base_level or 2
                continue
            if base_level is None:
                base_level = level
            norm_level = level - base_level + 1
            label = match.group(2).strip()
            entry_id = f"heading:{label}"
            entry = TreeEntry(entry_id=entry_id, label=label, node_id=entry_id, children=[])
            while stack and stack[-1][0] >= norm_level:
                stack.pop()
            if stack:
                stack[-1][1].children.append(entry)
            else:
                entries.append(entry)
            stack.append((norm_level, entry))
        return entries

    def _section_bodies(self, text: str) -> dict[str, tuple[str, int, int]]:
        """Slice document text into per-heading bodies and offsets."""

        text = text.replace("\r\n", "\n").replace("\r", "\n")
        lines = text.splitlines()
        offsets: list[int] = []
        pos = 0
        for line in lines:
            offsets.append(pos)
            pos += len(line) + 1  # assume single-character newline

        headings: list[tuple[int, int, str]] = []
        for idx, line in enumerate(lines):
            match = re.match(r"^(#{1,6})\s+(.*)", line)
            if not match:
                continue
            level = len(match.group(1))
            headings.append((idx, level, match.group(2).strip()))

        bodies: dict[str, tuple[str, int, int]] = {}
        for i, (idx, level, label) in enumerate(headings):
            end_idx = len(lines)
            for j in range(i + 1, len(headings)):
                next_idx, next_level, _ = headings[j]
                if next_level <= level:
                    end_idx = next_idx
                    break
            content = "\n".join(lines[idx + 1 : end_idx]).strip()
            start_offset = offsets[idx] if idx < len(offsets) else 0
            end_offset = offsets[end_idx] if end_idx < len(offsets) else len(text)
            bodies[f"heading:{label}"] = (content, start_offset, end_offset)
        return bodies

    def _build_document_graph(
        self,
        entries: list[TreeEntry],
        doc_identity: str,
        bodies: Optional[dict[str, tuple[str, int, int]]] = None,
    ) -> BackboneGraph:
        """Build a lightweight graph for the current document headings."""

        graph = BackboneGraph()
        bodies = bodies or self._section_bodies(self.document_text or "")
        edges = itertools.count()

        def attach(entry: TreeEntry, parent_id: Optional[str]) -> None:
            body_text, start, end = bodies.get(entry.entry_id, ("", 0, 0))
            node = Node(
                type="section",
                id=entry.entry_id,
                name=entry.label,
                semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
                body=BodySection(format="markdown", content=body_text),
                meta=MetaSection(
                    tags=[tag_for_origin("markdown")],
                    projection_hints={
                        "source": "markdown",
                        "path": doc_identity,
                        "anchor": entry.entry_id,
                        "start": start,
                        "end": end,
                        "uuid": f"{doc_identity}#{entry.entry_id}",
                        "tags": [tag_for_origin("markdown")],
                    },
                ),
            )
            graph.nodes[entry.entry_id] = node
            if parent_id:
                edge_id = f"edge:{next(edges)}"
                graph.edges[edge_id] = GraphEdge(
                    id=edge_id,
                    type="semantic",
                    from_id=parent_id,
                    to_id=entry.entry_id,
                    role="contains",
                )
            for child in entry.children:
                attach(child, entry.entry_id)

        for entry in entries:
            attach(entry, None)
        return graph

    def _offset_to_cursor(self, text: str, offset: int) -> tuple[int, int]:
        """Convert a character offset into (row, col) for the detail widget."""

        if offset < 0:
            return (0, 0)
        row = 0
        col = 0
        remaining = offset
        for line in text.splitlines(keepends=True):
            if remaining < len(line):
                col = remaining
                return (row, col)
            remaining -= len(line)
            row += 1
        return (row, 0)

    def _line_for_heading(self, label: str, text: str) -> Optional[int]:
        """Find the line index for a heading label."""

        lines = text.splitlines()
        for idx, line in enumerate(lines):
            if line.strip().startswith("#") and label in line:
                # Title stays at 0; subsequent headings shift down one to avoid landing above.
                return idx if idx == 0 else idx + 1
        return None

    def _extract_title(self, text: str, path: Path) -> str:
        """Pick a document title from the first H1 or fallback to filename."""

        for line in text.splitlines():
            match = re.match(r"^#\s+(.*)", line)
            if match:
                return match.group(1).strip()
        return path.stem.replace("_", " ").title()

    def _normalize_document_sources(self, docs: Optional[list[Path | LobbyDocument]]) -> List[LobbyDocument]:
        """Normalize mixed document inputs into LobbyDocument instances."""

        if docs is None:
            return self._default_document_sources()
        normalized: List[LobbyDocument] = []
        for item in docs:
            if isinstance(item, LobbyDocument):
                normalized.append(item)
            else:
                path = Path(item)
                normalized.append(LobbyDocument(path=path, label=path.stem.replace("_", " ").title(), text=None))
        return normalized

    def _default_document_sources(self) -> List[LobbyDocument]:
        """Discover markdown documents to list in the lobby."""

        docs: List[LobbyDocument] = []
        try:
            docs = self.lobby_provider.list_documents()
        except Exception:
            docs = []
        if not docs:
            fallback: List[LobbyDocument] = []
            for path in sorted(Path("docs/examples").glob("*.md")):
                text: Optional[str] = None
                try:
                    text = path.read_text(encoding="utf-8")
                except Exception:
                    text = None
                fallback.append(LobbyDocument(path=path, label=path.stem.replace("_", " ").title(), text=text))
            docs = fallback
        return docs

    def _build_lobby_entries(self) -> list[TreeEntry]:
        """Build lobby entries from discovered documents."""

        entries: list[TreeEntry] = []
        self.lobby_documents = {}
        for doc in self.document_sources:
            path = doc.path
            label = doc.label
            text = doc.text
            if text is None and path.exists():
                try:
                    text = path.read_text(encoding="utf-8")
                except Exception:
                    text = None
            if text:
                label = self._extract_title(text, path) or label
            entry_id = f"doc:{path.stem}"
            self.lobby_documents[entry_id] = LobbyDocument(path=path, label=label, text=text)
            entries.append(TreeEntry(entry_id=entry_id, label=label, node_id=None))
        entries.sort(key=lambda entry: entry.label.lower())
        return entries


def run(log_path: Path | None = None, snapshot_path: Path | None = None, bundle_path: Path | None = None) -> None:
    """Launch the textual viewer against the given graph source."""

    RhizomeTuiApp(log_path=log_path, snapshot_path=snapshot_path, bundle_path=bundle_path).run()
