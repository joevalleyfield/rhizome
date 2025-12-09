"""CLI to bridge notebook sessions into Rhizome events.

Accepts a simple notebook JSON (or Jupyter ipynb) and appends events to an
event log using the Notebook Bridge adapter.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Iterable, List, Tuple

from rhizome.event_log import append_events
from rhizome.identity import UUID, namespace_from_url, stable_uuid
from rhizome.notebook.bridge import NotebookCell, NotebookSession, session_to_events


def _read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _coalesce_source(raw_source: object) -> str:
    if isinstance(raw_source, list):
        return "".join(str(part) for part in raw_source)
    if raw_source is None:
        return ""
    return str(raw_source)


def _session_id(path: Path, explicit: str | None) -> str:
    if explicit:
        return explicit
    return path.stem


def _cell_id(raw: dict, idx: int, session_ns: UUID, source: str) -> str:
    cell_id = raw.get("id") or raw.get("cell_id")
    metadata = raw.get("metadata")
    if cell_id is None and isinstance(metadata, dict):
        cell_id = metadata.get("id")
    if cell_id:
        return str(cell_id)
    return stable_uuid(session_ns, f"cell-{idx}:{source}")


def _load_cells(data: dict, session_ns: UUID) -> List[NotebookCell]:
    cells_raw = data.get("cells")
    if not isinstance(cells_raw, list):
        raise ValueError("notebook JSON must include a 'cells' array")
    cells: List[NotebookCell] = []
    for idx, raw in enumerate(cells_raw):
        if not isinstance(raw, dict):
            raise ValueError("each cell entry must be an object")
        cell_type = str(raw.get("cell_type") or "code")
        source = _coalesce_source(raw.get("source"))
        cell_id = _cell_id(raw, idx, session_ns, source)
        cells.append(NotebookCell(id=cell_id, cell_type=cell_type, source=source))
    return cells


def _load_session(path: Path, session_id: str | None) -> NotebookSession:
    data = _read_json(path)
    sid = _session_id(path, session_id)
    session_ns = namespace_from_url(f"rhizome:notebook:{sid}")
    cells = _load_cells(data, session_ns)
    name = data.get("name")
    if name is not None:
        name = str(name)
    return NotebookSession(id=sid, cells=cells, name=name)


def _bridge_sessions(
    current: NotebookSession, previous: NotebookSession | None, *, actor: str | None, log: Path
) -> Tuple[int, Iterable[dict]]:
    events = session_to_events(current, previous=previous)
    # Attach actor if provided
    if actor:
        for ev in events:
            ev["actor"] = actor
    written = append_events(log, events)
    return len(events), written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Bridge notebook JSON/ipynb into Rhizome events")
    parser.add_argument("--in", dest="in_path", required=True, type=Path, help="Path to notebook JSON/ipynb")
    parser.add_argument("--prev", dest="prev_path", type=Path, help="Optional prior notebook JSON/ipynb for diffing")
    parser.add_argument("--session-id", dest="session_id", help="Override session id (defaults to filename stem)")
    parser.add_argument("--actor", dest="actor", help="Actor/agent emitting the events")
    parser.add_argument("--log", dest="log_path", required=True, type=Path, help="Path to events.jsonl to append")

    args = parser.parse_args(argv)

    current = _load_session(args.in_path, args.session_id)
    previous = _load_session(args.prev_path, args.session_id) if args.prev_path else None

    count, _ = _bridge_sessions(current, previous, actor=args.actor, log=args.log_path)
    print(f"appended {count} notebook events to {args.log_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
