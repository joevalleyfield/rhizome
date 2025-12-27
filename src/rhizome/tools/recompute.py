"""Recompute/reload harness for porcelain clients.

Validates and applies a batch of events (typically chunk edits) against the
current log, returning SnapshotId for success or a structured failure payload.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List, Optional

from rhizome.event_log import EventLogEntry, append_events, replay_events
from rhizome.graph import BackboneGraph, apply_event, reduce_events
from rhizome.snapshot import snapshot_dict
from rhizome.canonical_snapshot import snapshot_identity
from rhizome.projection.auto_advance import auto_advance_complete_projection
from rhizome.workspace import WorkspaceRefusal, require_workspace_context


def apply_batch(
    log_path: Path,
    batch_events: List[Dict[str, object]],
    preview: bool = False,
    quarantine: Optional[Path] = None,
    allowed_actors: Optional[List[str]] = None,
    allowed_tools: Optional[List[str]] = None,
) -> Dict[str, object]:
    """Validate and apply a batch of events; append to log unless preview.

    If validation fails, returns an error and optionally writes the batch to
    ``quarantine`` (JSONL) for audit.
    """

    try:
        require_workspace_context(log_path)
    except WorkspaceRefusal as exc:
        return {"status": "refused", "reason": exc.reason.value}

    base_graph = reduce_events(BackboneGraph(), replay_events(log_path))

    try:
        entries = [EventLogEntry.from_dict(raw) for raw in batch_events]
    except ValueError as exc:
        return {"status": "error", "error": str(exc), "event_id": None}

    last_entry: Optional[EventLogEntry] = None
    try:
        allowed_actor_set = set(allowed_actors) if allowed_actors else None
        allowed_tool_set = set(allowed_tools) if allowed_tools else None

        for entry in entries:
            if not _has_provenance(entry):
                raise ValueError("event missing provenance fields (actor or metadata.tool/version)")
            if allowed_actor_set is not None and entry.actor not in allowed_actor_set:
                raise ValueError(f"actor not permitted: {entry.actor}")
            if allowed_tool_set is not None:
                tool = (entry.metadata or {}).get("tool") if isinstance(entry.metadata, dict) else None
                if tool not in allowed_tool_set:
                    raise ValueError(f"tool not permitted: {tool}")
            last_entry = entry
            apply_event(base_graph, entry)
    except ValueError as exc:
        if quarantine:
            _write_quarantine(quarantine, batch_events, reason=str(exc), event_id=last_entry.id if last_entry else None)
        return {"status": "error", "error": str(exc), "event_id": last_entry.id if last_entry else None}

    ident = snapshot_identity(snapshot_dict(base_graph))
    if preview:
        return {
            "status": "ok",
            "preview": True,
            "applied": len(entries),
            "snapshot_id": ident["snapshot_id"],
            "canonical_version": ident["canonical_version"],
        }

    append_events(log_path, batch_events)
    auto_result = auto_advance_complete_projection(log_path)
    result = {
        "status": "ok",
        "preview": False,
        "applied": len(entries),
        "snapshot_id": ident["snapshot_id"],
        "canonical_version": ident["canonical_version"],
    }
    if auto_result.status != "ok":
        result["projection_sync"] = {
            "status": auto_result.status,
            "projection": auto_result.projection,
            "error": auto_result.error,
        }
    return result


def _load_batch(path: Optional[Path]) -> List[Dict[str, object]]:
    raw_text = path.read_text(encoding="utf-8") if path else sys.stdin.read()
    if not raw_text.strip():
        return []
    # Accept JSON lines or a JSON array.
    if raw_text.lstrip().startswith("["):
        data = json.loads(raw_text)
        if not isinstance(data, list):
            raise ValueError("batch JSON must be an array of events")
        return [item for item in data if isinstance(item, dict)]
    events: List[Dict[str, object]] = []
    for line in raw_text.splitlines():
        line = line.strip()
        if not line:
            continue
        events.append(json.loads(line))
    return events


def _has_provenance(entry: EventLogEntry) -> bool:
    if not entry.actor:
        return False
    meta = entry.metadata or {}
    tool = meta.get("tool") if isinstance(meta, dict) else None
    version = meta.get("version") if isinstance(meta, dict) else None
    return bool(tool) and bool(version)


def _write_quarantine(quarantine_path: Path, events: List[Dict[str, object]], *, reason: str, event_id: Optional[str]) -> None:
    quarantine_path.parent.mkdir(parents=True, exist_ok=True)
    with quarantine_path.open("a", encoding="utf-8") as f:
        for raw in events:
            record = {"reason": reason, "event_id": event_id, "event": raw}
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Recompute/reload harness for porcelain clients.")
    parser.add_argument("--log", type=Path, required=True, help="Path to events.jsonl")
    parser.add_argument(
        "--batch",
        type=Path,
        help="JSONL file of events to validate and apply; defaults to stdin when omitted.",
    )
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Validate and compute SnapshotId without appending to the log.",
    )
    parser.add_argument(
        "--quarantine",
        type=Path,
        help="Optional JSONL file to record rejected batches with reasons.",
    )
    parser.add_argument(
        "--allow-actor",
        action="append",
        dest="allowed_actors",
        help="Restrict to these actors (may be specified multiple times).",
    )
    parser.add_argument(
        "--allow-tool",
        action="append",
        dest="allowed_tools",
        help="Restrict to these tools (may be specified multiple times).",
    )
    args = parser.parse_args(argv)

    try:
        batch = _load_batch(args.batch)
    except ValueError as exc:  # pragma: no cover - trivial CLI guard
        print(json.dumps({"status": "error", "error": str(exc)}))
        return 1

    result = apply_batch(
        args.log,
        batch,
        preview=args.preview,
        quarantine=args.quarantine,
        allowed_actors=args.allowed_actors,
        allowed_tools=args.allowed_tools,
    )
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result.get("status") == "ok" else 1


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
