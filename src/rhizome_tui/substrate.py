"""Shared viewer substrate primitives: loading, filters, navigation, ordering."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Optional, Protocol, Sequence

from rhizome.event_log import EventLogEntry, replay_events
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.nodes import Node
from rhizome.task_graph_snapshot import load_graph_from_snapshot_path


@dataclass
class GraphFrame:
    """Loaded graph payload plus bookkeeping used by the viewer substrate."""

    graph: BackboneGraph
    event_count: int
    last_event: Optional[EventLogEntry]
    error: Optional[str]
    mode: str  # static | live
    source_label: str


class GraphSource(Protocol):
    """Source of graph data for the viewer substrate."""

    mode: str

    def load(self) -> GraphFrame:
        ...

    def label(self) -> str:
        ...

    def mtime(self) -> Optional[float]:
        ...


@dataclass
class SnapshotSource:
    """Load a static snapshot from disk."""

    path: Path
    mode: str = "static"

    def load(self) -> GraphFrame:
        if not self.path.exists():
            return GraphFrame(
                graph=BackboneGraph(),
                event_count=0,
                last_event=None,
                error="snapshot file missing",
                mode=self.mode,
                source_label=str(self.path),
            )
        try:
            graph = load_graph_from_snapshot_path(self.path)
        except Exception as exc:  # pragma: no cover - defensive
            return GraphFrame(
                graph=BackboneGraph(),
                event_count=0,
                last_event=None,
                error=f"snapshot error: {exc}",
                mode=self.mode,
                source_label=str(self.path),
            )
        return GraphFrame(
            graph=graph,
            event_count=0,
            last_event=None,
            error=None,
            mode=self.mode,
            source_label=str(self.path),
        )

    def label(self) -> str:
        return str(self.path)

    def mtime(self) -> Optional[float]:
        try:
            return self.path.stat().st_mtime
        except OSError:
            return None


@dataclass
class LogSource:
    """Replay an event log to derive the current graph."""

    path: Path
    mode: str = "live"

    def load(self) -> GraphFrame:
        if not self.path.exists():
            return GraphFrame(
                graph=BackboneGraph(),
                event_count=0,
                last_event=None,
                error="log file missing",
                mode=self.mode,
                source_label=str(self.path),
            )
        try:
            events = list(replay_events(self.path))
            graph = reduce_events(BackboneGraph(), events)
            last_event = events[-1] if events else None
            event_count = len(events)
            error = None
        except Exception as exc:  # pragma: no cover - defensive
            graph = BackboneGraph()
            last_event = None
            event_count = 0
            error = f"log error: {exc}"
        return GraphFrame(
            graph=graph,
            event_count=event_count,
            last_event=last_event,
            error=error,
            mode=self.mode,
            source_label=str(self.path),
        )

    def label(self) -> str:
        return str(self.path)

    def mtime(self) -> Optional[float]:
        try:
            return self.path.stat().st_mtime
        except OSError:
            return None


def stable_node_sort(nodes: Iterable[Node]) -> List[Node]:
    """Deterministically order nodes by name then id to keep navigation stable."""

    return sorted(nodes, key=lambda node: ((node.name or "").lower(), node.id))


@dataclass
class NavigationState:
    """Maintain cursor position with deterministic ordering."""

    ordered_ids: List[str]
    cursor_id: Optional[str] = None

    def __init__(self, node_ids: Sequence[str], cursor_id: Optional[str] = None) -> None:
        self.ordered_ids = sorted(node_ids)
        if cursor_id in self.ordered_ids:
            self.cursor_id = cursor_id
        else:
            self.cursor_id = self.ordered_ids[0] if self.ordered_ids else None

    def move(self, delta: int) -> None:
        if self.cursor_id is None or not self.ordered_ids:
            return
        idx = self.ordered_ids.index(self.cursor_id)
        idx = max(0, min(len(self.ordered_ids) - 1, idx + delta))
        self.cursor_id = self.ordered_ids[idx]

    def set_cursor(self, node_id: str) -> None:
        if node_id in self.ordered_ids:
            self.cursor_id = node_id


@dataclass
class FilterDefinition:
    """Describe a filter toggle available to the lens."""

    name: str
    label: str
    predicate: Callable[[Node], bool]
    mode: str = "exclude"  # exclude hides matching nodes, include keeps only matching
    default_active: bool = False

    def __post_init__(self) -> None:
        if self.mode not in {"exclude", "include"}:
            raise ValueError("filter mode must be 'exclude' or 'include'")


class FilterState:
    """Track filter predicates and whether they are active."""

    def __init__(self, filters: Iterable[FilterDefinition]) -> None:
        self._filters: Dict[str, FilterDefinition] = {}
        self._order: List[str] = []
        self._active: set[str] = set()
        for definition in filters:
            if definition.name in self._filters:
                raise ValueError(f"duplicate filter name {definition.name}")
            self._filters[definition.name] = definition
            self._order.append(definition.name)
            if definition.default_active:
                self._active.add(definition.name)

    def toggle(self, name: str) -> None:
        if name not in self._filters:
            raise KeyError(f"unknown filter {name}")
        if name in self._active:
            self._active.remove(name)
        else:
            self._active.add(name)

    def apply(self, graph: BackboneGraph) -> List[Node]:
        nodes = list(graph.nodes.values())
        for name in self._order:
            if name not in self._active:
                continue
            definition = self._filters[name]
            if definition.mode == "exclude":
                nodes = [node for node in nodes if not definition.predicate(node)]
            else:
                nodes = [node for node in nodes if definition.predicate(node)]
        return nodes

    @property
    def active_filters(self) -> List[str]:
        return [name for name in self._order if name in self._active]

    def descriptors(self) -> List[Dict[str, object]]:
        """Expose filter metadata for UI wiring."""

        return [
            {
                "name": name,
                "label": self._filters[name].label,
                "mode": self._filters[name].mode,
                "active": name in self._active,
            }
            for name in self._order
        ]
