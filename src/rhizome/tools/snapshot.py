"""CLI for saving and viewing graph snapshots."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
import json

from rhizome.event_log import replay_events
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.snapshot import diff_snapshots, load_snapshot, save_snapshot, snapshot_to_json, snapshot_dict
from rhizome.canonical_snapshot import snapshot_identity
from rhizome.snapshot_resolver import apply_manifest, resolve_snapshot_id
from rhizome.view import graph_to_json, view_graph, view_graph_dot


def _build_graph_from_log(log_path: Path) -> BackboneGraph:
    try:
        events = replay_events(log_path)
        return reduce_events(BackboneGraph(), events)
    except ValueError as exc:
        raise SystemExit(f"invalid event log {log_path}: {exc}") from None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Snapshot and view Rhizome graphs")
    sub = parser.add_subparsers(dest="cmd", required=True)

    save_p = sub.add_parser("save", help="Save snapshot from an event log")
    save_p.add_argument("--log", required=True, type=Path, help="Path to events.jsonl")
    save_p.add_argument("--out", required=True, type=Path, help="Path to write snapshot JSON")
    save_p.add_argument(
        "--rewrite-manifest",
        type=Path,
        action="append",
        default=[],
        help="Optional rewrite manifest(s) to resolve SnapshotId",
    )

    view_p = sub.add_parser("view", help="View a graph from log or snapshot")
    view_source = view_p.add_mutually_exclusive_group(required=True)
    view_source.add_argument("--log", type=Path, help="Path to events.jsonl")
    view_source.add_argument("--snapshot", type=Path, help="Path to snapshot JSON")
    view_p.add_argument(
        "--format",
        choices=["text", "dot", "json"],
        default="text",
        help="Output format (default: text)",
    )

    diff_p = sub.add_parser("diff", help="Diff two snapshots")
    diff_p.add_argument("--a", required=True, type=Path, help="Path to first snapshot JSON")
    diff_p.add_argument("--b", required=True, type=Path, help="Path to second snapshot JSON")

    args = parser.parse_args(argv)

    if args.cmd == "save":
        graph = _build_graph_from_log(args.log)
        save_snapshot(graph, args.out)
        ident = snapshot_identity(snapshot_dict(graph))
        resolved_id = _resolve_snapshot_id(ident["snapshot_id"], args.rewrite_manifest)
        print(f"wrote snapshot to {args.out}")
        print(f"SnapshotId: {ident['snapshot_id']}")
        if resolved_id != ident["snapshot_id"]:
            print(f"Resolved SnapshotId: {resolved_id}")
        return 0

    if args.cmd == "view":
        if args.log:
            graph = _build_graph_from_log(args.log)
        else:
            graph = load_snapshot(args.snapshot)
        if args.format == "dot":
            print(view_graph_dot(graph))
        elif args.format == "json":
            # Preserve golden fixtures by avoiding the extra newline added by print().
            sys.stdout.write(snapshot_to_json(graph))
        else:
            print(view_graph(graph))
        return 0

    if args.cmd == "diff":
        diff = diff_snapshots(args.a, args.b)
        print(json.dumps(diff, sort_keys=True, ensure_ascii=False, indent=2))
        return 0

    return 1


def _resolve_snapshot_id(snapshot_id: str, manifest_paths: list[Path]) -> str:
    if not manifest_paths:
        return snapshot_id
    manifests = []
    for path in manifest_paths:
        manifests.extend(apply_manifest(json.loads(path.read_text(encoding="utf-8"))))
    return resolve_snapshot_id(snapshot_id, manifests)


if __name__ == "__main__":
    sys.exit(main())
