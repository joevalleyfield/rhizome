"""CLI for viewing graphs, events, and bundles."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List

from rhizome.bundles import Bundle, load_bundle
from rhizome.event_log import replay_events
from rhizome.graph import BackboneGraph, GraphEdge, reduce_events
from rhizome.snapshot import load_snapshot_from_data
from rhizome.nodes import BodySection, MetaSection, Node, SemanticSection
from rhizome.projection.identity_warnings import identity_projection_warnings
from rhizome.view import (
    bundle_to_json,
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
        payload = json.loads(snapshot_path.read_text(encoding="utf-8"))
        if not isinstance(payload, dict):
            raise ValueError("snapshot must be a JSON mapping")
        schema_version = payload.get("schema_version")
        if isinstance(schema_version, str) and schema_version.startswith("task_graph"):
            return _load_graph_from_task_projection(payload)
        return load_snapshot_from_data(payload)
    raise ValueError("either --log or --snapshot is required")


_TASK_GRAPH_KIND_TO_NODE_TYPE = {
    "template": "definition",
    "capability": "annotation",
    "instance": "instance",
}


def _task_graph_node_type(kind: str | None) -> str:
    return _TASK_GRAPH_KIND_TO_NODE_TYPE.get(kind, "definition")


def _build_task_graph_node(entry: dict[str, object]) -> Node:
    node_id = entry.get("id")
    if not isinstance(node_id, str):
        raise ValueError("task graph node missing id")
    kind = entry.get("kind")
    summary = entry.get("summary")
    template_summary = entry.get("template_summary")
    content: object
    if isinstance(template_summary, dict):
        content = {"kind": kind, "summary": summary, "template_summary": template_summary}
    else:
        content = {"kind": kind, "summary": summary, "node": entry}
    return Node(
        type=_task_graph_node_type(kind if isinstance(kind, str) else None),
        id=node_id,
        name=summary if isinstance(summary, str) else None,
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="task_graph", content=content),
        meta=MetaSection(
            tags=[kind if isinstance(kind, str) else "task_graph"],
            created=None,
            modified=None,
            role=None,
            state=None,
            thread=None,
            projection_hints=None,
            order=None,
            lineage=None,
        ),
    )


def _load_graph_from_task_projection(payload: dict[str, object]) -> BackboneGraph:
    nodes_raw = payload.get("nodes")
    edges_raw = payload.get("edges")
    if not isinstance(nodes_raw, list) or not isinstance(edges_raw, list):
        raise ValueError("task graph projection payload missing nodes/edges")
    graph = BackboneGraph()
    for node_entry in nodes_raw:
        if not isinstance(node_entry, dict):
            continue
        graph.add_node(_build_task_graph_node(node_entry))
    schema_version = payload.get("schema_version")
    projection_source = schema_version if isinstance(schema_version, str) and schema_version else "task_graph"
    projection_template = {"source": projection_source, "origin": "task_graph"}
    for edge_entry in edges_raw:
        if not isinstance(edge_entry, dict):
            continue
        edge_id = edge_entry.get("id")
        edge_type = edge_entry.get("type")
        from_id = edge_entry.get("from")
        to_id = edge_entry.get("to")
        if not all(isinstance(value, str) for value in (edge_id, edge_type, from_id, to_id)):
            continue
        if from_id not in graph.nodes or to_id not in graph.nodes:
            continue
        if edge_id in graph.edges:
            continue
        role = edge_entry.get("description") if isinstance(edge_entry.get("description"), str) else None
        graph.add_edge(
            GraphEdge(
                id=edge_id,
                type=edge_type,
                from_id=from_id,
                to_id=to_id,
                role=role,
                projection=dict(projection_template),
            )
        )
    return graph


def _render_graph(graph: BackboneGraph, fmt: str, show_cell_outputs: bool = False, show_projection: bool = False) -> str:
    if fmt == "json":
        return graph_to_json(graph)
    if fmt == "dot":
        return view_graph_dot(graph, show_projection=show_projection)
    return view_graph(graph, show_cell_outputs=show_cell_outputs, show_projection=show_projection)


def _render_bundle_with_graph(bundle: Bundle, graph: BackboneGraph, fmt: str) -> str:
    subgraph = subgraph_for_ids(graph, bundle.nodes, bundle.edges)
    if fmt == "json":
        return bundle_to_json(bundle_to_subgraph_bundle(bundle, subgraph))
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
            print(bundle_to_json(bundle_payload))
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
