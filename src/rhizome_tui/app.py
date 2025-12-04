"""Terminal-based viewer that renders the identity projection TUI."""

from __future__ import annotations

import curses
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional, Sequence, Tuple

from rhizome.event_log import EventLogEntry, replay_events
from rhizome.graph import BackboneGraph, reduce_events

from rhizome_tui.projection import TreeEntry, TreeModel, render_detail, render_tree


@dataclass
class GraphSnapshot:
    graph: BackboneGraph
    event_count: int
    last_event: Optional[EventLogEntry]
    error: Optional[str]


@dataclass
class ViewerState:
    log_path: Path
    snapshot: GraphSnapshot
    tree: TreeModel
    flattened: List[Tuple[int, TreeEntry]]
    selected_index: int
    selected_entry_id: Optional[str]
    collapsed: set[str]
    tree_offset: int = 0


def run(log_path: Path) -> None:
    """Start the curses UI for the provided event log."""

    curses.wrapper(_run_curses, log_path)


def _run_curses(stdscr: "curses._CursesWindow", log_path: Path) -> None:
    curses.curs_set(0)
    stdscr.keypad(True)
    stdscr.timeout(200)

    state = _initialize_state(log_path)
    last_mtime = _log_mtime(log_path)
    last_check = time.monotonic()

    while True:
        height, width = stdscr.getmaxyx()
        tree_height = max(1, height - 1)
        _ensure_selection_visible(state, tree_height)
        _render_screen(stdscr, state, tree_height, width)

        ch = stdscr.getch()
        if ch != -1 and _handle_input(state, ch, tree_height):
            break

        now = time.monotonic()
        if now - last_check >= 0.5:
            new_mtime = _log_mtime(log_path)
            if new_mtime != last_mtime:
                _refresh_state(state)
                last_mtime = new_mtime
            last_check = now


def _initialize_state(log_path: Path) -> ViewerState:
    snapshot = _load_graph_snapshot(log_path)
    tree = render_tree(snapshot.graph)
    collapsed: set[str] = set()
    _apply_collapsed_state(tree.roots, collapsed)
    flattened = list(_flatten_tree(tree.roots))
    selected_index = 0 if flattened else -1
    selected_entry_id = flattened[0][1].entry_id if flattened else None
    return ViewerState(
        log_path=log_path,
        snapshot=snapshot,
        tree=tree,
        flattened=flattened,
        selected_index=selected_index,
        selected_entry_id=selected_entry_id,
        collapsed=collapsed,
    )


def _refresh_state(state: ViewerState) -> None:
    snapshot = _load_graph_snapshot(state.log_path)
    state.snapshot = snapshot
    state.tree = render_tree(snapshot.graph)
    _apply_collapsed_state(state.tree.roots, state.collapsed)
    state.flattened = list(_flatten_tree(state.tree.roots))
    if not state.flattened:
        state.selected_index = -1
        state.selected_entry_id = None
        state.tree_offset = 0
        return
    selected_index = _find_flatten_index(state.flattened, state.selected_entry_id)
    if selected_index is None:
        selected_index = 0
        state.selected_entry_id = state.flattened[0][1].entry_id
    state.selected_index = selected_index
    state.tree_offset = 0


def _load_graph_snapshot(log_path: Path) -> GraphSnapshot:
    if not log_path.exists():
        return GraphSnapshot(BackboneGraph(), 0, None, "log file missing")

    try:
        events = list(replay_events(log_path))
    except Exception as exc:  # pragma: no cover - defensive
        return GraphSnapshot(BackboneGraph(), 0, None, f"log error: {exc}")

    graph = reduce_events(BackboneGraph(), events)
    last_event = events[-1] if events else None
    return GraphSnapshot(graph=graph, event_count=len(events), last_event=last_event, error=None)


def _log_mtime(log_path: Path) -> Optional[float]:
    try:
        return log_path.stat().st_mtime
    except OSError:
        return None


def _flatten_tree(entries: Sequence[TreeEntry], depth: int = 0) -> Iterable[Tuple[int, TreeEntry]]:
    for entry in entries:
        yield depth, entry
        if entry.children and entry.expanded:
            yield from _flatten_tree(entry.children, depth + 1)


def _apply_collapsed_state(entries: Sequence[TreeEntry], collapsed: set[str]) -> None:
    for entry in entries:
        entry.expanded = entry.entry_id not in collapsed
        if entry.children:
            _apply_collapsed_state(entry.children, collapsed)


def _find_flatten_index(flattened: Sequence[Tuple[int, TreeEntry]], entry_id: Optional[str]) -> Optional[int]:
    if entry_id is None:
        return None
    for index, (_, entry) in enumerate(flattened):
        if entry.entry_id == entry_id:
            return index
    return None


def _selected_entry(state: ViewerState) -> Optional[TreeEntry]:
    if not state.flattened or state.selected_index < 0:
        return None
    return state.flattened[state.selected_index][1]


def _ensure_selection_visible(state: ViewerState, tree_height: int) -> None:
    if not state.flattened:
        state.tree_offset = 0
        state.selected_index = -1
        state.selected_entry_id = None
        return

    if state.selected_index < 0:
        state.selected_index = 0

    if state.selected_index >= len(state.flattened):
        state.selected_index = len(state.flattened) - 1

    entry = state.flattened[state.selected_index][1]
    state.selected_entry_id = entry.entry_id

    if state.selected_index < state.tree_offset:
        state.tree_offset = state.selected_index
    elif state.selected_index >= state.tree_offset + tree_height:
        state.tree_offset = state.selected_index - tree_height + 1


def _handle_input(state: ViewerState, ch: int, tree_height: int) -> bool:
    if ch in (ord("q"), ord("Q")):
        return True
    if ch in (curses.KEY_UP, ord("k")):
        _move_selection(state, -1, tree_height)
    if ch in (curses.KEY_DOWN, ord("j")):
        _move_selection(state, 1, tree_height)
    if ch in (curses.KEY_RIGHT, ord("l")):
        _set_expanded(state, True)
    if ch in (curses.KEY_LEFT, ord("h")):
        _set_expanded(state, False)
    if ch == ord(" "):
        _toggle_expanded(state)
    if ch == ord("r"):
        _refresh_state(state)
    return False


def _move_selection(state: ViewerState, delta: int, tree_height: int) -> None:
    if not state.flattened:
        return
    state.selected_index = max(0, min(len(state.flattened) - 1, state.selected_index + delta))
    entry = state.flattened[state.selected_index][1]
    state.selected_entry_id = entry.entry_id
    _ensure_selection_visible(state, tree_height)


def _set_expanded(state: ViewerState, expand: bool) -> None:
    entry = _selected_entry(state)
    if entry is None or not entry.children:
        return
    if expand:
        state.collapsed.discard(entry.entry_id)
    else:
        state.collapsed.add(entry.entry_id)
    _apply_collapsed_state(state.tree.roots, state.collapsed)
    state.flattened = list(_flatten_tree(state.tree.roots))
    state.selected_index = max(0, min(len(state.flattened) - 1, state.selected_index))
    if state.flattened:
        state.selected_entry_id = state.flattened[state.selected_index][1].entry_id


def _toggle_expanded(state: ViewerState) -> None:
    entry = _selected_entry(state)
    if entry is None or not entry.children:
        return
    if entry.entry_id in state.collapsed:
        state.collapsed.discard(entry.entry_id)
    else:
        state.collapsed.add(entry.entry_id)
    _apply_collapsed_state(state.tree.roots, state.collapsed)
    state.flattened = list(_flatten_tree(state.tree.roots))
    if not state.flattened:
        state.selected_index = -1
        state.selected_entry_id = None
        return
    state.selected_index = max(0, min(len(state.flattened) - 1, state.selected_index))
    state.selected_entry_id = state.flattened[state.selected_index][1].entry_id


def _render_screen(stdscr: "curses._CursesWindow", state: ViewerState, tree_height: int, width: int) -> None:
    stdscr.erase()
    rows, cols = stdscr.getmaxyx()
    usable_width = max(1, cols)
    tree_width = max(1, min(usable_width // 3 or 1, usable_width - 10))
    if tree_width >= usable_width - 1:
        tree_width = max(1, usable_width - 2)
    detail_start = tree_width + 1
    detail_width = max(1, usable_width - detail_start)
    _draw_tree(stdscr, state, tree_width, tree_height)
    _draw_detail(stdscr, state, detail_start, detail_width, tree_height)
    status = _build_status_line(state)
    status_row = max(0, rows - 1)
    if usable_width > 0:
        try:
            stdscr.addnstr(status_row, 0, status.ljust(usable_width), usable_width)
        except curses.error:
            pass
    stdscr.refresh()


def _draw_tree(stdscr: "curses._CursesWindow", state: ViewerState, tree_width: int, tree_height: int) -> None:
    for row in range(tree_height):
        stdscr.addnstr(row, 0, " " * tree_width, tree_width)

    for display_index in range(tree_height):
        flat_index = state.tree_offset + display_index
        if flat_index >= len(state.flattened):
            break
        depth, entry = state.flattened[flat_index]
        prefix = " "
        if entry.children:
            prefix = "▾" if entry.expanded else "▸"
        label = f"{'  ' * depth}{prefix} {entry.label}"
        truncated = label[: tree_width - 1] if tree_width > 1 else label[: tree_width]
        attr = curses.A_REVERSE if flat_index == state.selected_index else curses.A_NORMAL
        stdscr.addnstr(display_index, 0, truncated, tree_width - 1 if tree_width > 1 else tree_width, attr)


def _draw_detail(
    stdscr: "curses._CursesWindow", state: ViewerState, start_x: int, width: int, tree_height: int
) -> None:
    lines = []
    entry = _selected_entry(state)
    if entry is None:
        lines = ["(no nodes)"]
    elif entry.node_id:
        lines = render_detail(entry.node_id, state.snapshot.graph).splitlines()
    else:
        lines = [entry.label]

    for row in range(tree_height):
        stdscr.addnstr(row, start_x, " " * width, width)

    for row, line in enumerate(lines[:tree_height]):
        truncated = line[:width - 1] if width > 1 else line[:width]
        stdscr.addnstr(row, start_x, truncated, width, curses.A_NORMAL)


def _build_status_line(state: ViewerState) -> str:
    last = "(no events)"
    if state.snapshot.last_event:
        evt = state.snapshot.last_event
        last = f"{evt.type} {evt.id[:8]} {evt.ts}"
    error = f" | error: {state.snapshot.error}" if state.snapshot.error else ""
    instructions = "q=quit ↑↓ move ←/→ collapse/expand space toggle r reload"
    return f"log: {state.log_path} | events: {state.snapshot.event_count} | last: {last}{error} | {instructions}"
