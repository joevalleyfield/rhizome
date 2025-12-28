"""CLI for the source-tree projection."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Iterable, List

from rhizome.canonical_snapshot import snapshot_identity
from rhizome.event_log import EventLogEntry, replay_events
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.projection.source_tree import plan_source_tree_changes
from rhizome.snapshot import load_snapshot, save_snapshot, snapshot_dict
from rhizome.snapshot_resolver import apply_manifest, resolve_snapshot_id
from rhizome.projection.frontier import (
    load_projection_frontier,
    projection_frontier_matches,
    refresh_projection_frontier,
)
from rhizome.projection.source_tree_apply import apply_source_tree_events
from rhizome.workspace import (
    WorkspaceRefusal,
    require_complete_projection,
    require_projection_choice,
    require_projection_scope,
    require_workspace_context,
)

TOOL_NAME = "source_tree"
TOOL_VERSION = "0.1.0"


def _load_canonical(log_path: Path) -> BackboneGraph:
    graph = BackboneGraph()
    if log_path.exists():
        reduce_events(graph, replay_events(log_path))
    return graph


def _base_snapshot_path(root: Path, projection: str) -> Path:
    return root / ".rhizome" / "projections" / projection / "base_snapshot.json"


def _load_base_snapshot(root: Path, projection: str) -> BackboneGraph:
    path = _base_snapshot_path(root, projection)
    if not path.exists():
        raise FileNotFoundError(path)
    return load_snapshot(path)


def _build_surface_graph(nodes_dir: Path, *, timestamp: str | None, actor: str | None, context: str | None) -> BackboneGraph:
    events = plan_source_tree_changes(nodes_dir, BackboneGraph(), timestamp=timestamp, actor=actor, context=context)
    graph = BackboneGraph()
    reduce_events(graph, _as_log_entries(events))
    return graph


def _as_log_entries(events: Iterable[dict]) -> List[EventLogEntry]:
    return [EventLogEntry.from_dict(evt) for evt in events]


def _render(events: List[dict], fmt: str) -> str:
    if fmt == "json":
        return json.dumps(events, indent=2, ensure_ascii=False)
    return f"{len(events)} event(s) planned"


def _resolve_snapshot_id(snapshot_id: str, manifest_paths: list[Path]) -> str:
    if not manifest_paths:
        return snapshot_id
    manifests = []
    for path in manifest_paths:
        manifests.extend(apply_manifest(json.loads(path.read_text(encoding="utf-8"))))
    return resolve_snapshot_id(snapshot_id, manifests)


def _refuse(reason: str) -> int:
    print(json.dumps({"status": "refused", "reason": reason}, ensure_ascii=False))
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Plan/apply source-tree projection changes")
    parser.add_argument("--nodes-dir", type=Path, default=Path("nodes"), help="Path to node directory (default: nodes/)")
    parser.add_argument("--log", type=Path, default=Path("events.jsonl"), help="Event log path (default: events.jsonl)")
    parser.add_argument("--projection", help="Projection name (required when multiple projections are declared)")
    parser.add_argument("--snapshot", type=Path, help="Optional snapshot output after apply")
    parser.add_argument(
        "--rewrite-manifest",
        type=Path,
        action="append",
        default=[],
        help="Optional rewrite manifest(s) to resolve SnapshotId when writing snapshot",
    )
    parser.add_argument("--format", choices=["text", "json"], default="text", help="Output format for dry-run (default: text)")
    parser.add_argument("--apply", action="store_true", help="Append events to the log (dry-run by default)")
    parser.add_argument("--actor", help="Actor to stamp on emitted events")
    parser.add_argument("--context", help="Context to stamp on emitted events")
    parser.add_argument("--timestamp", help="Optional ISO timestamp override for emitted events")
    privilege_group = parser.add_mutually_exclusive_group()
    privilege_group.add_argument("--repair", action="store_true", help="reserved privileged mode (no behavior yet)")
    privilege_group.add_argument("--import", dest="import_mode", action="store_true", help="reserved privileged mode (no behavior yet)")

    args = parser.parse_args(argv)

    try:
        nodes_context = require_workspace_context(args.nodes_dir)
    except WorkspaceRefusal as exc:
        return _refuse(exc.reason.value)
    try:
        log_context = require_workspace_context(args.log)
    except WorkspaceRefusal as exc:
        return _refuse(exc.reason.value)
    if nodes_context.root_path != log_context.root_path:
        return _refuse("workspace_boundary")
    try:
        projection = require_projection_choice(nodes_context, args.projection, allow_default=True)
    except WorkspaceRefusal as exc:
        return _refuse(exc.reason.value)
    try:
        require_complete_projection(nodes_context)
    except WorkspaceRefusal as exc:
        return _refuse(exc.reason.value)
    try:
        require_projection_scope(nodes_context, projection)
    except WorkspaceRefusal as exc:
        return _refuse(exc.reason.value)
    base_snapshot = _base_snapshot_path(nodes_context.root_path, projection)
    if not projection_frontier_matches(
        nodes_context.root_path,
        projection,
        args.log,
        base_snapshot_path=base_snapshot,
    ):
        return _refuse("projection_frontier_mismatch")

    if args.import_mode:
        canonical = BackboneGraph()
    else:
        try:
            canonical = _load_base_snapshot(nodes_context.root_path, projection)
        except FileNotFoundError:
            return _refuse("projection_base_snapshot_missing")
    try:
        events = plan_source_tree_changes(
            args.nodes_dir, canonical, timestamp=args.timestamp, actor=args.actor, context=args.context
        )
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    if not args.apply:
        print(_render(events, args.format))
        return 0

    if not events:
        print("no source-tree changes detected")
        return 0

    actor = args.actor or TOOL_NAME
    privileged_mode = None
    if args.repair:
        privileged_mode = "repair"
    elif args.import_mode:
        privileged_mode = "import"
    try:
        result = apply_source_tree_events(
            args.log,
            events,
            actor=actor,
            default_actor=TOOL_NAME,
            privileged_mode=privileged_mode,
            tool=TOOL_NAME,
            version=TOOL_VERSION,
            allowed_actors=[actor],
        )
    except SystemExit as exc:
        print(str(exc), file=sys.stderr)
        return 1

    canonical = _load_canonical(args.log)

    base_snapshot.parent.mkdir(parents=True, exist_ok=True)
    surface_graph = _build_surface_graph(
        args.nodes_dir,
        timestamp=args.timestamp,
        actor=args.actor,
        context=args.context,
    )
    save_snapshot(surface_graph, base_snapshot)
    base_ident = snapshot_identity(snapshot_dict(surface_graph))
    current = load_projection_frontier(nodes_context.root_path, projection)
    refresh_projection_frontier(
        nodes_context.root_path,
        projection,
        args.log,
        carrier_kind=current.carrier_kind if current else None,
        carrier_revision=current.carrier_revision if current else None,
        base_snapshot_id=base_ident["snapshot_id"],
    )

    if args.snapshot:
        args.snapshot.parent.mkdir(parents=True, exist_ok=True)
        save_snapshot(canonical, args.snapshot)
        ident = snapshot_identity(snapshot_dict(canonical))
        resolved = _resolve_snapshot_id(ident["snapshot_id"], args.rewrite_manifest)
        print(f"wrote snapshot to {args.snapshot}")
        print(f"SnapshotId: {ident['snapshot_id']}")
        if args.rewrite_manifest:
            print(f"Resolved SnapshotId: {resolved}")

    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
