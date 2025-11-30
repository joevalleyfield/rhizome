"""CLI for the source-tree projection."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Iterable, List

from rhizome.event_log import EventLogEntry, append_events, replay_events
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.projection.source_tree import plan_source_tree_changes
from rhizome.snapshot import save_snapshot


def _load_canonical(log_path: Path) -> BackboneGraph:
    graph = BackboneGraph()
    if log_path.exists():
        reduce_events(graph, replay_events(log_path))
    return graph


def _as_log_entries(events: Iterable[dict]) -> List[EventLogEntry]:
    return [EventLogEntry.from_dict(evt) for evt in events]


def _render(events: List[dict], fmt: str) -> str:
    if fmt == "json":
        return json.dumps(events, indent=2, ensure_ascii=False)
    return f"{len(events)} event(s) planned"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Plan/apply source-tree projection changes")
    parser.add_argument("--nodes-dir", type=Path, default=Path("nodes"), help="Path to node directory (default: nodes/)")
    parser.add_argument("--log", type=Path, default=Path("events.jsonl"), help="Event log path (default: events.jsonl)")
    parser.add_argument("--snapshot", type=Path, help="Optional snapshot output after apply")
    parser.add_argument("--format", choices=["text", "json"], default="text", help="Output format for dry-run (default: text)")
    parser.add_argument("--apply", action="store_true", help="Append events to the log (dry-run by default)")
    parser.add_argument("--actor", help="Actor to stamp on emitted events")
    parser.add_argument("--context", help="Context to stamp on emitted events")
    parser.add_argument("--timestamp", help="Optional ISO timestamp override for emitted events")

    args = parser.parse_args(argv)

    canonical = _load_canonical(args.log)
    events = plan_source_tree_changes(args.nodes_dir, canonical, timestamp=args.timestamp, actor=args.actor, context=args.context)

    if not args.apply:
        print(_render(events, args.format))
        return 0

    if not events:
        print("no source-tree changes detected")
        return 0

    appended = append_events(args.log, events)
    reduce_events(canonical, appended)

    if args.snapshot:
        args.snapshot.parent.mkdir(parents=True, exist_ok=True)
        save_snapshot(canonical, args.snapshot)
        print(f"wrote snapshot to {args.snapshot}")

    print(f"appended {len(appended)} event(s) to {args.log}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
