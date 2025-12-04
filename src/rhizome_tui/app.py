"""Textual-based viewer for the minimal projection TUI."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional
from textual.app import App, ComposeResult
from textual.containers import Container
from textual.widget import Widget
from textual.widgets import Static, TextArea, Tree
from textual.widgets._tree import TreeNode

from rhizome.event_log import EventLogEntry, replay_events
from rhizome.graph import BackboneGraph, reduce_events

from rhizome_tui.projection import Projection, TreeEntry, TreeModel, projection_registry


@dataclass
class GraphSnapshot:
    graph: BackboneGraph
    event_count: int
    last_event: Optional[EventLogEntry]
    error: Optional[str]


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
    Tree {
        width: 40%;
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
    #help-overlay {
        width: 60%;
        max-height: 70%;
        dock: top;
        margin: 1;
        padding: 1;
        border: round $accent;
        background: $surface;
        align: center middle;
        layer: overlay;
    }
    #help-overlay.hidden {
        display: none;
    }
    """

    BINDINGS = [
        ("q", "quit", "Quit"),
        ("r", "refresh", "Reload log"),
        ("p", "cycle_projection", "Switch projection"),
        ("space", "toggle_node", "Toggle branch"),
        ("e", "expand_all", "Expand all branches"),
        ("c", "collapse_all", "Collapse all branches"),
        ("t", "focus_tree", "Focus tree"),
        ("d", "focus_detail", "Focus detail"),
        ("u", "toggle_uuid_suffix", "Toggle UUID suffix"),
        ("?", "toggle_help", "Show help"),
        ("escape", "toggle_help", "Hide help"),
    ]

    snapshot: GraphSnapshot
    tree_model: TreeModel
    selected_entry_id: Optional[str]
    last_mtime: Optional[float]
    entry_nodes: Dict[str, TreeNode]
    projection_name: str
    active_projection: Projection
    show_uuid_suffix: bool
    help_widget: Static
    help_visible: bool
    last_focus: Optional[Widget]
    tree_widget: Tree
    detail_widget: TextArea
    status_widget: Static

    def __init__(self, log_path: Path, **kwargs):
        super().__init__(**kwargs)
        self.log_path = log_path
        self.snapshot = GraphSnapshot(BackboneGraph(), 0, None, None)
        self.tree_model = TreeModel([])
        self.selected_entry_id = None
        self.last_mtime = None
        self.entry_nodes = {}
        self.projection_name = projection_registry.default_name()
        self.active_projection = projection_registry.get(self.projection_name)
        self.show_uuid_suffix = False
        self.help_visible = False
        self.last_focus = None

    def compose(self) -> ComposeResult:
        with Container(id="main"):
            yield Tree("Nodes", id="tree")
            yield TextArea("", id="detail", read_only=True, show_cursor=False)
        yield Static("", id="status")
        yield Static("", id="help-overlay", classes="hidden")

    async def on_mount(self) -> None:
        self.tree_widget = self.query_one("#tree", Tree)
        self.detail_widget = self.query_one("#detail", TextArea)
        self.status_widget = self.query_one("#status", Static)
        self.help_widget = self.query_one("#help-overlay", Static)
        self.tree_widget.show_root = False
        self.set_interval(1.0, self._periodic_refresh)
        self._refresh_graph(force=True)
        self.tree_widget.focus()

    def _periodic_refresh(self) -> None:
        self._refresh_graph()

    def _refresh_graph(self, *, force: bool = False) -> None:
        mtime = self._log_mtime()
        if not force and self.last_mtime == mtime:
            return
        self.last_mtime = mtime
        self.snapshot = self._load_graph_snapshot()
        self.active_projection = projection_registry.get(self.projection_name)
        self.tree_model = self.active_projection.render_tree(self.snapshot.graph)
        self._rebuild_tree()
        self._update_status()
        self._update_detail_from_selection()

    def _load_graph_snapshot(self) -> GraphSnapshot:
        if not self.log_path.exists():
            return GraphSnapshot(BackboneGraph(), 0, None, "log file missing")
        try:
            events = list(replay_events(self.log_path))
        except Exception as exc:
            return GraphSnapshot(BackboneGraph(), 0, None, f"log error: {exc}")
        graph = reduce_events(BackboneGraph(), events)
        last_event = events[-1] if events else None
        return GraphSnapshot(graph=graph, event_count=len(events), last_event=last_event, error=None)

    def _log_mtime(self) -> Optional[float]:
        try:
            return self.log_path.stat().st_mtime
        except OSError:
            return None

    def _rebuild_tree(self) -> None:
        root = self.tree_widget.root
        root.remove_children()
        root.label = "Nodes"
        self.entry_nodes.clear()
        for entry in self.tree_model.roots:
            self._add_tree_entry(root, entry)
        root.expand()
        self._select_entry(self.selected_entry_id or self._first_entry_id())

    def _entry_label(self, entry: TreeEntry) -> str:
        label = entry.label
        if self.show_uuid_suffix and entry.node_id:
            label = f"{label} [{entry.node_id[-8:]}]"
        return label

    def _add_tree_entry(self, parent: TreeNode, entry: TreeEntry) -> None:
        node = parent.add(self._entry_label(entry))
        node.data = entry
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
        self.tree_widget.focus()

    def action_focus_detail(self) -> None:
        self.detail_widget.focus()

    def action_toggle_uuid_suffix(self) -> None:
        self.show_uuid_suffix = not self.show_uuid_suffix
        self._rebuild_tree()

    def _first_entry_id(self) -> Optional[str]:
        if not self.tree_model.roots:
            return None
        return self.tree_model.roots[0].entry_id

    def _select_entry(self, entry_id: Optional[str]) -> None:
        if entry_id and entry_id in self.entry_nodes:
            node = self.entry_nodes[entry_id]
        elif self.entry_nodes:
            node = next(iter(self.entry_nodes.values()))
        else:
            node = self.tree_widget.root
        if node is None:
            return
        self.tree_widget.select_node(node)
        self.selected_entry_id = node.data.entry_id if node.data else None
        self._update_detail_from_selection()

    def _update_detail_from_selection(self) -> None:
        node = self.tree_widget.cursor_node
        entry = getattr(node, "data", None)
        text = "(no nodes)"
        if isinstance(entry, TreeEntry):
            if entry.node_id:
                text = self.active_projection.render_detail(entry.node_id, self.snapshot.graph)
            else:
                text = entry.label
        self.detail_widget.text = text

    def _update_status(self) -> None:
        status = self._build_status_line()
        self.status_widget.update(status)

    def _build_status_line(self) -> str:
        last = "(no events)"
        if self.snapshot.last_event:
            evt = self.snapshot.last_event
            last = f"{evt.type} {evt.id[:8]} {evt.ts}"
        error_part = f" | error: {self.snapshot.error}" if self.snapshot.error else ""
        instr = (
            "q=quit ↑↓/←→ nav space toggle r reload p cycle"
            " e expand_all c collapse_all t tree d detail u uuid"
        )
        projection_label = self.active_projection.label if self.active_projection else self.projection_name
        return (
            f"log: {self.log_path} | projection: {projection_label} | events: {self.snapshot.event_count} | last: {last}"
            f"{error_part} | {instr}"
        )

    def _build_help_text(self) -> str:
        lines = ["Keybindings:"]
        max_key_width = max(len(key) for key, *_ in self.BINDINGS)
        for key, _, description in self.BINDINGS:
            padded_key = key.ljust(max_key_width)
            lines.append(f"{padded_key} — {description}")
        return "\n".join(lines)

    async def on_tree_node_selected(self, event: Tree.NodeSelected) -> None:
        entry = getattr(event.node, "data", None)
        if isinstance(entry, TreeEntry):
            self.selected_entry_id = entry.entry_id
            self._update_detail_from_selection()

    def action_refresh(self) -> None:
        self._refresh_graph(force=True)

    def action_cycle_projection(self) -> None:
        self.projection_name = projection_registry.next_projection(self.projection_name)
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
            self.last_focus = getattr(self, "focused", None)
            self.help_widget.focus()
        else:
            self.help_widget.add_class("hidden")
            focus_target = self.last_focus or self.tree_widget
            focus_target.focus()


def run(log_path: Path) -> None:
    """Launch the textual viewer against the given log."""

    RhizomeTuiApp(log_path).run()
