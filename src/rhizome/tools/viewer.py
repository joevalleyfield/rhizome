"""CLI for viewing graphs, events, and bundles."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from rhizome.bundles import Bundle, load_bundle
from rhizome.event_log import replay_events
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.snapshot import load_snapshot
from rhizome.view import subgraph_for_ids, view_bundle, view_events, view_graph, view_graph_dot


def _build_graph_from_log(log_path: Path) -> BackboneGraph:
    events = replay_events(log_path)
    return reduce_events(BackboneGraph(), events)


def _load_graph(log_path: Path | None, snapshot_path: Path | None) -> BackboneGraph:
    if log_path:
        return _build_graph_from_log(log_path)
    if snapshot_path:
        return load_snapshot(snapshot_path)
    raise ValueError("either log_path or snapshot_path must be provided")


def _render_graph(graph: BackboneGraph, fmt: str) -> str:
    if fmt == "dot":
        return view_graph_dot(graph)
    return view_graph(graph)


def _render_bundle_with_graph(bundle: Bundle, graph: BackboneGraph, fmt: str) -> str:
    subgraph = subgraph_for_ids(graph, bundle.nodes, bundle.edges)
    if fmt == "dot":
        return _render_graph(subgraph, fmt)
    bundle_text = view_bundle(bundle)
    graph_text = _render_graph(subgraph, "text")
    return bundle_text + "\n\n" + graph_text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="View Rhizome graphs, events, and bundles")
    sub = parser.add_subparsers(dest="cmd", required=True)

    graph_p = sub.add_parser("graph", help="View a graph from a log or snapshot")
    graph_source = graph_p.add_mutually_exclusive_group(required=True)
    graph_source.add_argument("--log", type=Path, help="Path to events.jsonl")
    graph_source.add_argument("--snapshot", type=Path, help="Path to snapshot.json")
    graph_p.add_argument(
        "--format",
        choices=["text", "dot"],
        default="text",
        help="Output format (default: text)",
    )

    events_p = sub.add_parser("events", help="View events from a log")
    events_p.add_argument("--log", required=True, type=Path, help="Path to events.jsonl")

    bundle_p = sub.add_parser("bundle", help="View a bundle (and optional subgraph)")
    bundle_p.add_argument("--bundle", required=True, type=Path, help="Path to bundle.yaml")
    bundle_source = bundle_p.add_mutually_exclusive_group(required=False)
    bundle_source.add_argument("--log", type=Path, help="Path to events.jsonl")
    bundle_source.add_argument("--snapshot", type=Path, help="Path to snapshot.json")
    bundle_p.add_argument(
        "--format",
        choices=["text", "dot"],
        default="text",
        help="Output format (default: text)",
    )

    args = parser.parse_args(argv)

    if args.cmd == "graph":
        graph = _load_graph(args.log, args.snapshot)
        print(_render_graph(graph, args.format))
        return 0

    if args.cmd == "events":
        events = list(replay_events(args.log))
        print(view_events(events))
        return 0

    if args.cmd == "bundle":
        bundle = load_bundle(args.bundle)
        graph: BackboneGraph | None = None
        if args.log or args.snapshot:
            graph = _load_graph(args.log, args.snapshot)
        if args.format == "dot" and graph is None:
            parser.error("DOT output for bundles requires --log or --snapshot to build a graph.")
        if graph is None:
            print(view_bundle(bundle))
        else:
            print(_render_bundle_with_graph(bundle, graph, args.format))
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
