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

from rhizome.identity import UUID, namespace_from_url, stable_uuid
from rhizome.notebook.bridge import NotebookCell, NotebookSession, session_to_events
from rhizome.tools.recompute import apply_batch
from rhizome.workspace import WorkspaceRefusal, require_workspace_context

TOOL_NAME = "notebook_bridge"
TOOL_VERSION = "0.1.0"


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


def _stamp_provenance(
    events: Iterable[dict], *, actor: str | None, tool: str = TOOL_NAME, version: str = TOOL_VERSION
) -> List[dict]:
    stamped: List[dict] = []
    for raw in events:
        event = dict(raw)
        if actor:
            event["actor"] = actor
        metadata = event.get("metadata") or {}
        if not isinstance(metadata, dict):
            raise ValueError("notebook event metadata must be an object")
        metadata.setdefault("tool", tool)
        metadata.setdefault("version", version)
        event["metadata"] = metadata
        stamped.append(event)
    return stamped


def _bridge_sessions(
    current: NotebookSession, previous: NotebookSession | None, *, actor: str | None, log: Path
) -> Tuple[dict, List[dict]]:
    try:
        require_workspace_context(log)
    except WorkspaceRefusal as exc:
        return {"status": "refused", "reason": exc.reason.value}, []
    events = _stamp_provenance(session_to_events(current, previous=previous), actor=actor)
    result = apply_batch(log, events, preview=False)
    return result, events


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

    result, events = _bridge_sessions(current, previous, actor=args.actor, log=args.log_path)
    if result.get("status") != "ok":
        print(json.dumps(result, ensure_ascii=False))
        return 1
    print(json.dumps({"status": "ok", "applied": len(events), "log": str(args.log_path)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
