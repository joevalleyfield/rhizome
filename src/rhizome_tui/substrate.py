"""Shared viewer substrate primitives: loading, filters, navigation, ordering."""

from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Optional, Protocol, Sequence
import time

from rhizome.bundles import load_bundle
from rhizome.event_log import EventLogEntry, replay_events
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.nodes import Node
from rhizome.snapshot import snapshot_dict
from rhizome.canonical_snapshot import snapshot_identity
from rhizome.task_graph_snapshot import load_graph_from_snapshot_path
from rhizome.view import subgraph_for_ids


@dataclass
class GraphFrame:
    """Loaded graph payload plus bookkeeping used by the viewer substrate."""

    graph: BackboneGraph
    event_count: int
    last_event: Optional[EventLogEntry]
    error: Optional[str]
    mode: str  # static | live
    source_label: str
    snapshot_id: Optional[str] = None
    refreshed_at: float | None = None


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
                refreshed_at=time.time(),
            )
        try:
            raw_payload = _snapshot_payload_from_file(self.path)
            graph = load_graph_from_snapshot_path(self.path)
            snapshot_payload = raw_payload or snapshot_dict(graph)
            snapshot_id = snapshot_identity(snapshot_payload)["snapshot_id"]
        except Exception as exc:  # pragma: no cover - defensive
            return GraphFrame(
                graph=BackboneGraph(),
                event_count=0,
                last_event=None,
                error=f"snapshot error: {exc}",
                mode=self.mode,
                source_label=str(self.path),
                refreshed_at=time.time(),
            )
        return GraphFrame(
            graph=graph,
            event_count=0,
            last_event=None,
            error=None,
            mode=self.mode,
            source_label=str(self.path),
            snapshot_id=snapshot_id,
            refreshed_at=time.time(),
        )

    def label(self) -> str:
        return str(self.path)

    def mtime(self) -> Optional[float]:
        try:
            return self.path.stat().st_mtime
        except OSError:
            return None


def _snapshot_payload_from_file(path: Path) -> Dict[str, object]:
    """Load snapshot payload from disk, ignoring embedded identity metadata."""

    try:
        loaded = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    if not isinstance(loaded, dict):
        return {}
    # Strip identity block if present; keep semantic payload only.
    return {k: v for k, v in loaded.items() if k != "identity"}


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
                refreshed_at=time.time(),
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
            refreshed_at=time.time(),
        )

    def label(self) -> str:
        return str(self.path)

    def mtime(self) -> Optional[float]:
        try:
            return self.path.stat().st_mtime
        except OSError:
            return None


@dataclass
class BundleSource:
    """Load a bundle-scoped subgraph using an underlying graph source."""

    bundle_path: Path
    base_source: GraphSource
    mode: str = "static"

    def __post_init__(self) -> None:
        # Mirror the base source mode (static vs live).
        self.mode = getattr(self.base_source, "mode", self.mode)

    def load(self) -> GraphFrame:
        try:
            bundle = load_bundle(self.bundle_path)
        except Exception as exc:
            return GraphFrame(
                graph=BackboneGraph(),
                event_count=0,
                last_event=None,
                error=f"bundle error: {exc}",
                mode=self.mode,
                source_label=self.label(),
                refreshed_at=time.time(),
            )

        base_frame = self.base_source.load()
        subgraph = subgraph_for_ids(base_frame.graph, bundle.nodes, bundle.edges)
        return GraphFrame(
            graph=subgraph,
            event_count=base_frame.event_count,
            last_event=base_frame.last_event,
            error=base_frame.error,
            mode=self.mode,
            source_label=self.label(),
            refreshed_at=time.time(),
        )

    def label(self) -> str:
        return f"bundle:{self.bundle_path} via {self.base_source.label()}"

    def mtime(self) -> Optional[float]:
        times: List[float] = []
        try:
            times.append(self.bundle_path.stat().st_mtime)
        except OSError:
            pass
        base_mtime = self.base_source.mtime()
        if base_mtime is not None:
            times.append(base_mtime)
        return max(times) if times else None


@dataclass
class ReducerSource:
    """Load a graph from a reducer/event provider for live viewing."""

    provider: Callable[[], Iterable[EventLogEntry]]
    label_text: str = "reducer"
    mode: str = "live"
    backoff_seconds: float = 1.0
    time_fn: Callable[[], float] = time.time
    _last_mtime: Optional[float] = None
    _failure_count: int = 0
    _next_allowed: float = 0.0
    _last_frame: Optional[GraphFrame] = None

    def load(self) -> GraphFrame:
        now = self.time_fn()
        if now < self._next_allowed and self._last_frame is not None:
            # Respect backoff window; return last known frame/error.
            return self._last_frame

        try:
            events = list(self.provider())
            graph = reduce_events(BackboneGraph(), events)
            last_event = events[-1] if events else None
            error = None
            self._failure_count = 0
            self._next_allowed = now
            event_count = len(events)
        except Exception as exc:  # pragma: no cover - defensive
            graph = BackboneGraph()
            last_event = None
            error = f"reducer error: {exc}"
            self._failure_count += 1
            self._next_allowed = now + self.backoff_seconds * (2 ** (self._failure_count - 1))
            event_count = 0
        self._last_mtime = time.time()
        frame = GraphFrame(
            graph=graph,
            event_count=event_count,
            last_event=last_event,
            error=error,
            mode=self.mode,
            source_label=self.label(),
            refreshed_at=self._last_mtime,
        )
        self._last_frame = frame
        return frame

    def label(self) -> str:
        return self.label_text

    def mtime(self) -> Optional[float]:
        # Always advance to encourage refresh in live mode.
        return self.time_fn()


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


class FocusState:
    """Track focus among named targets (tree/detail/filters/etc)."""

    def __init__(self, targets: Sequence[str], current: Optional[str] = None) -> None:
        self._order: List[str] = list(dict.fromkeys(targets))  # preserve order, drop dupes
        if not self._order:
            raise ValueError("focus requires at least one target")
        self.current = current if current in self._order else self._order[0]

    def focus(self, target: str) -> None:
        if target in self._order:
            self.current = target

    def cycle(self, delta: int = 1) -> None:
        if not self._order:
            return
        idx = self._order.index(self.current)
        idx = (idx + delta) % len(self._order)
        self.current = self._order[idx]

    def targets(self) -> List[str]:
        return list(self._order)


@dataclass
class FilterDefinition:
    """Describe a filter toggle available to the lens."""

    name: str
    label: str
    predicate: Callable[[Node], bool]
    mode: str = "exclude"  # exclude hides matching nodes, include keeps only matching
    default_active: bool = False
    group: Optional[str] = None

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
                "group": self._filters[name].group,
            }
            for name in self._order
        ]


@dataclass
class DetailField:
    """Single labeled detail value."""

    label: str
    value: str


@dataclass
class DetailSection:
    """Collection of detail fields grouped under a title."""

    title: str
    fields: List[DetailField] = field(default_factory=list)
    body: Optional[str] = None

    def render_lines(self) -> List[str]:
        lines: List[str] = [self.title + ":"]
        for field_entry in self.fields:
            lines.append(f"- {field_entry.label}: {field_entry.value}")
        if self.body:
            if self.fields:
                lines.append("")
            lines.extend(self.body.splitlines())
        if len(lines) == 1 and lines[0].endswith(":"):
            lines.append("  (none)")
        return lines


@dataclass
class DetailDocument:
    """Structured detail content lenses can render to text."""

    header: Optional[str] = None
    sections: List[DetailSection] = field(default_factory=list)

    def render_text(self) -> str:
        lines: List[str] = []
        if self.header:
            lines.append(self.header)
        for section in self.sections:
            if lines:
                lines.append("")
            lines.extend(section.render_lines())
        return "\n".join(lines)
