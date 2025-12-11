"""CLI for viewing graphs, events, and bundles."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List

from rhizome.bundles import Bundle, load_bundle
from rhizome.event_log import replay_events
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.task_graph_snapshot import load_graph_from_snapshot_path
from rhizome.canonical_snapshot import snapshot_identity
from rhizome.snapshot_resolver import apply_manifest, resolve_snapshot_id
from rhizome.projection.identity_warnings import identity_projection_warnings
from rhizome.view import (
    bundle_to_json_with_snapshot_identity,
    events_to_json,
    graph_to_json,
    subgraph_for_ids,
    view_bundle,
    view_events,
    view_graph,
    view_graph_dot,
)


ALLOWED_FORMATS = ("text", "dot", "json")


def _build_graph_from_log(log_path: Path) -> BackboneGraph:
    events = replay_events(log_path)
    return reduce_events(BackboneGraph(), events)


def _load_graph(log_path: Path | None, snapshot_path: Path | None) -> BackboneGraph:
    if log_path is not None:
        return _build_graph_from_log(log_path)
    if snapshot_path is not None:
        return load_graph_from_snapshot_path(snapshot_path)
    raise ValueError("either --log or --snapshot is required")




def _render_graph(graph: BackboneGraph, fmt: str, show_cell_outputs: bool = False, show_projection: bool = False) -> str:
    if fmt == "json":
        return graph_to_json(graph)
    if fmt == "dot":
        return view_graph_dot(graph, show_projection=show_projection)
    return view_graph(graph, show_cell_outputs=show_cell_outputs, show_projection=show_projection)


def _render_bundle_with_graph(bundle: Bundle, graph: BackboneGraph, fmt: str) -> str:
    subgraph = subgraph_for_ids(graph, bundle.nodes, bundle.edges)
    if fmt == "json":
        return bundle_to_json_with_snapshot_identity(bundle_to_subgraph_bundle(bundle, subgraph), subgraph)
    if fmt == "dot":
        return _render_graph(subgraph, fmt)
    bundle_text = view_bundle(bundle)
    graph_text = _render_graph(subgraph, "text")
    return bundle_text + "\n\n" + graph_text


def bundle_to_subgraph_bundle(bundle: Bundle, graph: BackboneGraph) -> Bundle:
    """Create a Bundle describing only items present in the provided graph."""
    node_ids = sorted(nid for nid in bundle.nodes if nid in graph.nodes)
    edge_ids = sorted(eid for eid in bundle.edges if eid in graph.edges)
    event_ids = sorted(bundle.events)
    return Bundle(
        id=bundle.id,
        name=bundle.name,
        nodes=node_ids,
        edges=edge_ids,
        events=event_ids,
        metadata=bundle.metadata,
    )


def _load_conversation_structural_bundle(path: Path) -> dict | None:
    """Attempt to load a structural conversation bundle (nodes+edges+metadata)."""

    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None

    if not isinstance(raw, dict):
        return None
    nodes = raw.get("nodes")
    edges = raw.get("edges")
    if not isinstance(nodes, list) or not isinstance(edges, list):
        return None
    if any(not isinstance(node, dict) for node in nodes):
        return None
    if any(not isinstance(edge, dict) for edge in edges):
        return None
    return raw


def _view_conversation_structural_bundle(bundle: dict) -> str:
    nodes = bundle.get("nodes", [])
    edges = bundle.get("edges", [])
    lines: list[str] = [
        "Conversation Structural Bundle",
        f"Nodes ({len(nodes)}):",
    ]
    def _order_key(node: dict) -> tuple[int, str]:
        projection = node.get("metadata", {}).get("projection", {}) if isinstance(node.get("metadata"), dict) else {}
        order = projection.get("projection_order")
        return (order if isinstance(order, int) else 10**9, str(node.get("id", "")))

    for node in sorted(nodes, key=_order_key):
        projection = node.get("metadata", {}).get("projection", {})
        role = node.get("metadata", {}).get("role")
        order = projection.get("projection_order")
        order_part = f" order={order}" if isinstance(order, int) else ""
        role_part = f" role={role}" if isinstance(role, str) else ""
        lines.append(f"- {node.get('id')} [{node.get('annotation_type')}] {role_part}{order_part}".rstrip())

    lines.append(f"Edges ({len(edges)}):")
    for edge in edges:
        semantic = edge.get("semantic_type") or edge.get("role")
        lines.append(f"- {edge.get('from')} -> {edge.get('to')} [{semantic}]")

    metadata = bundle.get("metadata") if isinstance(bundle.get("metadata"), dict) else {}
    if metadata:
        lines.append("Metadata:")
        for key, value in sorted(metadata.items()):
            lines.append(f"- {key}: {value}")
    return "\n".join(lines)


def _resolve_format(fmt: str | None) -> str:
    fmt = (fmt or "text").lower()
    if fmt not in ALLOWED_FORMATS:
        raise ValueError(f"unsupported format: {fmt}")
    return fmt


def _render_projection_warnings(graph: BackboneGraph, fmt: str) -> str:
    warnings = identity_projection_warnings(graph)
    if fmt == "json":
        payloads: List[dict] = []
        for warning in warnings:
            entry: dict = {
                "message": warning.message,
            }
            if warning.reference:
                entry["reference"] = warning.reference
            if warning.event_refs:
                entry["events"] = [
                    {"label": ref.label(), **({"detail": ref.detail()} if ref.detail() else {})}
                    for ref in warning.event_refs
                ]
            payloads.append(entry)
        return json.dumps(payloads, indent=2, ensure_ascii=False)

    lines: list[str] = ["Projection warnings:"]
    if warnings:
        for warning in warnings:
            lines.append(f"- {warning.message}")
            if warning.event_refs:
                events_line = ", ".join(ref.label() for ref in warning.event_refs)
                lines.append(f"    events: {events_line}")
                for ref in warning.event_refs:
                    detail = ref.detail()
                    if detail:
                        lines.append(f"      {detail}")
            if warning.reference:
                lines.append(f"    -> see {warning.reference}")
    else:
        lines.append("  (none)")
    return "\n".join(lines)


def _snapshot_identity_text(snapshot_path: Path, manifest_paths: list[Path]) -> str:
    graph = load_graph_from_snapshot_path(snapshot_path)
    ident = snapshot_identity(graph_to_json_dict(graph))
    resolved = _resolve_snapshot_id(ident["snapshot_id"], manifest_paths)
    lines = [f"SnapshotId: {ident['snapshot_id']}"]
    if manifest_paths:
        lines.append(f"Resolved SnapshotId: {resolved}")
    return "\n".join(lines)


def graph_to_json_dict(graph: BackboneGraph) -> dict:
    return json.loads(graph_to_json(graph))


def _resolve_snapshot_id(snapshot_id: str, manifest_paths: list[Path]) -> str:
    if not manifest_paths:
        return snapshot_id
    manifests = []
    for path in manifest_paths:
        manifests.extend(apply_manifest(json.loads(path.read_text(encoding="utf-8"))))
    return resolve_snapshot_id(snapshot_id, manifests)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="View Rhizome graphs, events, and bundles")
    sub = parser.add_subparsers(dest="cmd", required=True)

    graph_p = sub.add_parser("graph", help="View a graph from a log or snapshot")
    graph_source = graph_p.add_mutually_exclusive_group(required=True)
    graph_source.add_argument("--log", type=Path, help="Path to events.jsonl")
    graph_source.add_argument("--snapshot", type=Path, help="Path to snapshot.json")
    graph_p.add_argument(
        "--format",
        choices=list(ALLOWED_FORMATS),
        default="text",
        help="Output format (default: text)",
    )
    graph_p.add_argument(
        "--cells-only",
        action="store_true",
        help="Restrict graph output to notebook cell nodes",
    )
    graph_p.add_argument(
        "--show-cell-outputs",
        action="store_true",
        help="Include cell output types in text view (no effect for dot/json)",
    )
    graph_p.add_argument(
        "--rewrite-manifest",
        type=Path,
        action="append",
        default=[],
        help="Optional rewrite manifest(s) to resolve SnapshotId when using --snapshot",
    )
    graph_p.add_argument(
        "--show-projection",
        action="store_true",
        help="Include projection metadata in text and DOT outputs",
    )

    events_p = sub.add_parser("events", help="View events from a log")
    events_p.add_argument("--log", required=True, type=Path, help="Path to events.jsonl")
    events_p.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        help="Output format (default: text)",
    )

    bundle_p = sub.add_parser("bundle", help="View a bundle (and optional subgraph)")
    bundle_p.add_argument("--bundle", required=True, type=Path, help="Path to bundle.yaml")
    bundle_source = bundle_p.add_mutually_exclusive_group(required=False)
    bundle_source.add_argument("--log", type=Path, help="Path to events.jsonl")
    bundle_source.add_argument("--snapshot", type=Path, help="Path to snapshot.json")
    bundle_p.add_argument(
        "--format",
        choices=list(ALLOWED_FORMATS),
        default="text",
        help="Output format (default: text)",
    )

    warnings_p = sub.add_parser("warnings", help="Inspect identity projection invariants")
    warnings_p.add_argument("--log", required=True, type=Path, help="Path to events.jsonl")
    warnings_p.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        help="Render warnings in text or json (default: text)",
    )

    args = parser.parse_args(argv)
    output_format = _resolve_format(getattr(args, "format", None))

    if args.cmd == "graph":
        graph = _load_graph(args.log, args.snapshot)
        if args.cells_only:
            cell_ids = [nid for nid, node in graph.nodes.items() if node.body.format == "cell"]
            graph = subgraph_for_ids(graph, cell_ids, [])
        if args.snapshot:
            ident_text = _snapshot_identity_text(args.snapshot, args.rewrite_manifest)
            print(ident_text)
        print(_render_graph(graph, output_format, show_cell_outputs=args.show_cell_outputs, show_projection=getattr(args, "show_projection", False)))
        return 0

    if args.cmd == "events":
        events = list(replay_events(args.log))
        if output_format == "json":
            print(events_to_json(events))
        else:
            print(view_events(events))
        return 0

    if args.cmd == "bundle":
        try:
            bundle = load_bundle(args.bundle)
        except ValueError:
            conversation_bundle = _load_conversation_structural_bundle(args.bundle)
            if conversation_bundle is None:
                raise
            if output_format == "json":
                print(json.dumps(conversation_bundle, indent=2, ensure_ascii=False))
            elif output_format == "dot":
                parser.error("DOT output is not supported for conversation structural bundles.")
            else:
                print(_view_conversation_structural_bundle(conversation_bundle))
            return 0
        graph: BackboneGraph | None = None
        if args.log or args.snapshot:
            graph = _load_graph(args.log, args.snapshot)
        if output_format in {"dot", "json"} and graph is None:
            parser.error(f"{output_format.upper()} output for bundles requires --log or --snapshot to build a graph.")
        if output_format == "json":
            bundle_payload = bundle_to_subgraph_bundle(bundle, graph) if graph else bundle
            print(bundle_to_json_with_snapshot_identity(bundle_payload, graph))
        elif graph is None:
            print(view_bundle(bundle))
        else:
            print(_render_bundle_with_graph(bundle, graph, output_format))
        return 0

    if args.cmd == "warnings":
        graph = _load_graph(args.log, None)
        print(_render_projection_warnings(graph, output_format))
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
