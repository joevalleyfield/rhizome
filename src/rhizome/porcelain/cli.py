"""Rhizome porcelain CLI skeleton.

The porcelain layer exposes human-oriented commands that wrap Schema v0
primitives. At this stage the CLI only validates argument structure and
returns a pending notice; command bodies will be filled in as plumbing firms
up.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


PENDING_MESSAGE = (
    "Porcelain command structure is in place. "
    "Behavior will land in subsequent changes."
)


def _add_new(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    new_parser = subparsers.add_parser("new", help="create new nodes")
    new_sub = new_parser.add_subparsers(dest="node_type", required=True)

    definition = new_sub.add_parser("definition", help="create a definition node")
    definition.add_argument("name", help="human name for the node")

    instance = new_sub.add_parser("instance", help="create an instance node")
    instance.add_argument("name", help="human name for the instance")
    instance.add_argument("--of", dest="definition", required=True, help="definition this instance realizes")

    annotation = new_sub.add_parser("annotation", help="create an annotation node")
    annotation.add_argument("name", help="human name for the annotation")
    annotation.add_argument("--md", dest="markdown", type=Path, required=True, help="markdown file to attach")


def _add_edit(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    edit = subparsers.add_parser("edit", help="edit a node in $EDITOR")
    edit.add_argument("name", help="node name or UUID to edit")


def _add_link(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    link = subparsers.add_parser("link", help="create a semantic edge between nodes")
    link.add_argument("source", help="source node name or UUID")
    link.add_argument("verb", help="semantic verb, e.g., uses, implements")
    link.add_argument("target", help="target node name or UUID")


def _add_annotate(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    annotate = subparsers.add_parser("annotate", help="attach an annotation to a node")
    annotate.add_argument("target", help="node name or UUID to annotate")
    annotate.add_argument("--md", dest="markdown", type=Path, required=True, help="markdown file to attach")


def _add_graph(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    graph = subparsers.add_parser("graph", help="graph inspection commands")
    graph_sub = graph.add_subparsers(dest="graph_command", required=True)

    view = graph_sub.add_parser("view", help="render graph views")
    view.add_argument("--log", type=Path, help="event log to replay")
    view.add_argument("--snapshot", type=Path, help="snapshot file to view")
    view.add_argument("--format", choices=["text", "dot"], default="text", help="output format")


def _add_snapshot(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    snapshot = subparsers.add_parser("snapshot", help="snapshot operations")
    snapshot_sub = snapshot.add_subparsers(dest="snapshot_command", required=True)

    save = snapshot_sub.add_parser("save", help="persist a snapshot from a log")
    save.add_argument("--log", type=Path, required=True, help="event log to replay")
    save.add_argument("--out", type=Path, required=True, help="where to write the snapshot JSON")


def _add_log(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    log = subparsers.add_parser("log", help="event log helpers")
    log_sub = log.add_subparsers(dest="log_command", required=True)

    append = log_sub.add_parser("append", help="append a JSON event from stdin")
    append.add_argument("--log", type=Path, required=True, help="event log file")

    replay = log_sub.add_parser("replay", help="replay log to stdout")
    replay.add_argument("--log", type=Path, required=True, help="event log file")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="rhizome", description="Rhizome porcelain CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    _add_new(subparsers)
    _add_edit(subparsers)
    _add_link(subparsers)
    _add_annotate(subparsers)
    _add_graph(subparsers)
    _add_snapshot(subparsers)
    _add_log(subparsers)

    return parser


def _pending() -> int:
    print(PENDING_MESSAGE, file=sys.stderr)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    # Command handlers will be implemented incrementally; for now we validate
    # the surface and return a pending notice.
    return _pending()


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
