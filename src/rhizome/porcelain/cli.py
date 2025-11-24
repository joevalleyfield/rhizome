"""Rhizome porcelain CLI wrapping Schema v0 plumbing."""

from __future__ import annotations

import argparse
import os
import shlex
import sys
import yaml
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, Tuple

import json

from rhizome.bundle_acceptance import plan_bundle_acceptance, proposal_from_dict
from rhizome.event_log import append_events, replay_events
from rhizome.graph import BackboneGraph, reduce_events
from rhizome.ids import random_uuid
from rhizome.nodes import BodySection, MetaSection, Node, SemanticEdge, SemanticSection, dump_node, load_node, node_from_dict
from rhizome.snapshot import load_snapshot, save_snapshot
from rhizome.view import view_graph, view_graph_dot


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _node_to_mapping(node: Node) -> Dict[str, object]:
    data: Dict[str, object] = {
        "type": node.type,
        "id": node.id,
        "name": node.name,
        "semantic": {
            "inputs": [],
            "outputs": [],
            "edges": [
                {
                    "kind": edge.kind,
                    "to": edge.to,
                    **({"role": edge.role} if edge.role else {}),
                }
                for edge in node.semantic.edges
            ],
        },
        "body": {
            "format": node.body.format,
            "content": node.body.content,
        },
        "meta": {
            "tags": list(node.meta.tags),
            **({"created": node.meta.created} if node.meta.created else {}),
            **({"modified": node.meta.modified} if node.meta.modified else {}),
            **({"order": node.meta.order} if getattr(node.meta, "order", None) is not None else {}),
        },
    }
    if data["name"] is None:
        del data["name"]
    return data


def _append_event(log_path: Path, etype: str, payload: Dict[str, object]) -> None:
    event = {
        "id": random_uuid(),
        "ts": _now_iso(),
        "type": etype,
        "actor": None,
        "context": None,
        "payload": payload,
    }
    append_events(log_path, [event])


def _sanitize_name(name: str) -> str:
    return name.strip().replace(" ", "-")


def _node_path(nodes_dir: Path, name: str) -> Path:
    return nodes_dir / f"{_sanitize_name(name)}.yaml"


def _ensure_dirs(nodes_dir: Path) -> None:
    nodes_dir.mkdir(parents=True, exist_ok=True)


def _index_nodes(nodes_dir: Path) -> Tuple[Dict[str, Node], Dict[str, Node], Dict[str, Node]]:
    by_id: Dict[str, Node] = {}
    by_name: Dict[str, Node] = {}
    by_name_lower: Dict[str, Node] = {}
    if not nodes_dir.exists():
        return by_id, by_name, by_name_lower
    for path in sorted(nodes_dir.glob("*.yaml")):
        node = load_node(path)
        by_id[node.id] = node
        if node.name:
            by_name[node.name] = node
            by_name_lower[node.name.lower()] = node
    return by_id, by_name, by_name_lower


def _resolve_node(
    identifier: str, nodes_dir: Path, *, allow_prefix: bool = True, allow_prompt: bool = True
) -> Node:
    by_id, by_name, by_name_lower = _index_nodes(nodes_dir)

    ident_lower = identifier.lower()
    if identifier in by_id:
        return by_id[identifier]
    if identifier in by_name:
        return by_name[identifier]
    if ident_lower in by_name_lower:
        return by_name_lower[ident_lower]

    prefix_matches = []
    name_prefix_matches = []
    suffix_matches = []
    if allow_prefix:
        prefix_matches = [node for node_id, node in by_id.items() if node_id.lower().startswith(ident_lower)]
        name_prefix_matches = [node for name, node in by_name.items() if name.lower().startswith(ident_lower)]
        suffix_matches = [node for name, node in by_name.items() if name.lower().endswith(ident_lower)]

    candidates = {node.id: node for node in prefix_matches + name_prefix_matches + suffix_matches}.values()
    if len(candidates) == 1:
        return next(iter(candidates))
    if candidates:
        options = sorted(candidates, key=lambda n: (n.name or n.id))
        names = ", ".join(n.name or n.id for n in options)
        if allow_prompt and sys.stdin.isatty():
            print(f"Ambiguous node '{identifier}'. Options:")
            for idx, node in enumerate(options, start=1):
                print(f"{idx}) {node.name or node.id}")
            try:
                choice = input("Select number (or press Enter to abort): ").strip()
            except (EOFError, KeyboardInterrupt):
                raise SystemExit(f"ambiguous node name '{identifier}'. Matches: {names}") from None
            if not choice:
                raise SystemExit(f"ambiguous node name '{identifier}'. Matches: {names}")
            try:
                idx = int(choice)
            except ValueError:
                raise SystemExit(f"invalid selection: {choice}") from None
            if idx < 1 or idx > len(options):
                raise SystemExit(f"selection out of range: {choice}")
            return options[idx - 1]
        raise SystemExit(f"ambiguous node name '{identifier}'. Matches: {names}")
    raise SystemExit(f"unknown node: {identifier}")


def _new_node(node_type: str, name: str, body: str) -> Node:
    return Node(
        type=node_type,
        id=random_uuid(),
        name=name,
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="markdown", content=body),
        meta=MetaSection(tags=[], created=_now_iso(), modified=None),
    )


def _handle_new(args: argparse.Namespace) -> int:
    nodes_dir: Path = args.nodes_dir
    log_path: Path = args.log
    _ensure_dirs(nodes_dir)

    if args.node_type == "definition":
        node = _new_node("definition", args.name, "")
    elif args.node_type == "instance":
        if not args.definition:
            raise SystemExit("instance requires --of to reference a definition")
        parent = _resolve_node(args.definition, nodes_dir, allow_prefix=args.allow_prefix, allow_prompt=args.prompt)
        node = _new_node("instance", args.name, f"Instance of {parent.name or parent.id}")
        node.semantic.edges.append(
            # Keep embedded edge to convey realization relationship in-node.
            # A separate event edge could be emitted later if desired.
            SemanticEdge(kind="semantic", to=parent.id, role="instance_of")
        )
    elif args.node_type == "annotation":
        content = args.markdown.read_text(encoding="utf-8")
        node = _new_node("annotation", args.name, content)
    else:  # pragma: no cover - argparse guards
        raise SystemExit(f"unsupported node type: {args.node_type}")

    path = _node_path(nodes_dir, node.name or node.id)
    dump_node(node, path)
    _append_event(log_path, "node_created", {"node": _node_to_mapping(node)})
    print(path)
    return 0


def _handle_link(args: argparse.Namespace) -> int:
    nodes_dir: Path = args.nodes_dir
    log_path: Path = args.log
    _ensure_dirs(nodes_dir)
    source = _resolve_node(args.source, nodes_dir, allow_prefix=args.allow_prefix, allow_prompt=args.prompt)
    target = _resolve_node(args.target, nodes_dir, allow_prefix=args.allow_prefix, allow_prompt=args.prompt)

    edge = {
        "id": random_uuid(),
        "type": "semantic",
        "from": source.id,
        "to": target.id,
        "role": args.verb,
    }
    _append_event(log_path, "edge_created", {"edge": edge})
    print(f"linked {source.name or source.id} {args.verb} {target.name or target.id}")
    return 0


def _handle_annotate(args: argparse.Namespace) -> int:
    nodes_dir: Path = args.nodes_dir
    log_path: Path = args.log
    _ensure_dirs(nodes_dir)

    target = _resolve_node(args.target, nodes_dir, allow_prefix=args.allow_prefix, allow_prompt=args.prompt)
    content = args.markdown.read_text(encoding="utf-8")
    annotation_name = args.markdown.stem
    node = _new_node("annotation", annotation_name, content)

    path = _node_path(nodes_dir, node.name or node.id)
    dump_node(node, path)
    _append_event(log_path, "node_created", {"node": _node_to_mapping(node)})

    edge = {
        "id": random_uuid(),
        "type": "annotation",
        "from": node.id,
        "to": target.id,
    }
    _append_event(log_path, "edge_created", {"edge": edge})
    print(f"annotated {target.name or target.id} with {node.name}")
    return 0


def _handle_bundle_apply(args: argparse.Namespace) -> int:
    nodes_dir: Path = args.nodes_dir
    log_path: Path = args.log
    _ensure_dirs(nodes_dir)

    proposal_data = json.loads(args.proposal.read_text(encoding="utf-8"))
    nodes_data = proposal_data.get("nodes", [])
    edges_data = proposal_data.get("edges", [])

    # 1. Create nodes
    for node_data in nodes_data:
        # Reconstruct Node object to validate and dump
        try:
            node = node_from_dict(node_data)
        except ValueError as exc:
            print(f"skipping invalid node {node_data.get('id')}: {exc}", file=sys.stderr)
            continue

        path = _node_path(nodes_dir, node.name or node.id)
        dump_node(node, path)
        _append_event(log_path, "node_created", {"node": _node_to_mapping(node)})
        print(f"created node {node.id} ({node.name})")

    # 2. Create edges
    for edge_data in edges_data:
        # Edges in proposal are already dicts suitable for event payload,
        # but we should ensure they have an ID if missing (though proposal should have them).
        if "id" not in edge_data:
            edge_data["id"] = random_uuid()
        
        _append_event(log_path, "edge_created", {"edge": edge_data})
        print(f"created edge {edge_data['id']} ({edge_data.get('role', 'edge')})")

    return 0


    return 0


def _handle_bundle_export(args: argparse.Namespace) -> int:
    from rhizome.bundles import load_bundle

    nodes_dir: Path = args.nodes_dir
    _ensure_dirs(nodes_dir)
    
    bundle = load_bundle(args.bundle)

    graph = _graph_from_log(args.log)

    # Load all nodes in the bundle, prefer on-disk nodes and fall back to graph state.
    nodes: Dict[str, Node] = {}
    for node_id in bundle.nodes:
        loaded = None
        try:
            loaded = _resolve_node(node_id, nodes_dir, allow_prefix=False, allow_prompt=False)
        except SystemExit:
            loaded = None
        if loaded is None and node_id in graph.nodes:
            loaded = graph.nodes[node_id]
        if loaded is None:
            print(f"warning: node {node_id} not found on disk or in graph", file=sys.stderr)
            continue
        nodes[node_id] = loaded

    # Load all edges in the bundle
    bundle_edge_ids = set(bundle.edges)
    bundle_edges = [e for e in graph.edges.values() if e.id in bundle_edge_ids]
    
    # Reconstruct tree
    # Find root: node with no incoming 'section' edge from within the bundle?
    # Or just look for 'document' tag.
    
    root = None
    for node in nodes.values():
        if "document" in node.meta.tags:
            root = node
            break
    
    if not root:
        print("error: no document root found in bundle", file=sys.stderr)
        return 1

    def _node_sort_key(node_id: str) -> tuple[str, str]:
        node = nodes.get(node_id)
        if node and node.name:
            return (node.name.lower(), node.id)
        return ("", node_id)

    # Helper to get children
    def get_children(parent_id: str) -> List[str]:
        # Find edges from parent to children with role='section'
        children = []
        for edge in bundle_edges:
            if edge.from_id == parent_id and edge.role == "section":
                children.append(edge.to_id)

        # Sort children using 'next' edges
        if not children:
            return []

        # Build next map
        next_map = {}
        for edge in bundle_edges:
            if edge.role == "next" and edge.from_id in children and edge.to_id in children:
                next_map[edge.from_id] = edge.to_id

        # Find first child (not a target of any next edge among children)
        targets = set(next_map.values())
        start_candidates = [child for child in children if child not in targets]
        start_node = sorted(start_candidates, key=_node_sort_key)[0] if start_candidates else None

        if not start_node:
            # Cycle or broken chain? Sort deterministically by name/id.
            return sorted(children, key=_node_sort_key)

        sorted_children = [start_node]
        curr = start_node
        while curr in next_map:
            curr = next_map[curr]
            sorted_children.append(curr)

        return sorted_children

    # Recursive render
    lines = []
    
    def render(node_id: str):
        if node_id not in nodes:
            return
        node = nodes[node_id]
        
        # Render body
        # If it's a heading, we need to reconstruct the hashes?
        # The body content usually contains the text.
        # In parse_markdown_bundle, heading body is the content *under* the heading.
        # The heading text itself is in node.name.
        # We need to reconstruct the heading line.
        
        level = 0
        for tag in node.meta.tags:
            if tag.startswith("h") and tag[1:].isdigit():
                level = int(tag[1:])
                break
        
        if level > 0:
            lines.append(f"{'#' * level} {node.name}")
            lines.append("")
        
        if node.body.content.strip():
            lines.append(node.body.content)
            lines.append("")
            
        # Render children
        for child_id in get_children(node_id):
            render(child_id)

    # Render root (document)
    # Document node body contains the preamble/intro text.
    # It doesn't have a heading level usually.
    if root.body.content.strip():
        lines.append(root.body.content)
        lines.append("")
        
    for child_id in get_children(root.id):
        render(child_id)
        
    output = "\n".join(lines)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(output, encoding="utf-8")
    print(f"exported markdown to {args.out}")
    return 0


def _load_proposal_data(path: Path) -> Dict[str, object]:
    raw_text = path.read_text(encoding="utf-8")
    try:
        proposal_data = json.loads(raw_text)
    except json.JSONDecodeError:
        try:
            proposal_data = yaml.safe_load(raw_text)
        except yaml.YAMLError as exc:
            raise SystemExit(f"failed to parse proposal as JSON or YAML: {exc}") from exc
    if not isinstance(proposal_data, dict):
        raise SystemExit("proposal must parse to a mapping with bundle/nodes/edges")
    return proposal_data


def _handle_bundle_accept(args: argparse.Namespace) -> int:
    if args.from_md:
        if not args.from_md.exists():
            raise SystemExit(f"markdown file not found: {args.from_md}")
        from rhizome.markdown import parse_markdown_bundle

        proposal_obj = parse_markdown_bundle(args.from_md)
        proposal_payload: Dict[str, object] = {
            "bundle": proposal_obj.bundle.__dict__,
            "nodes": proposal_obj.nodes,
            "edges": proposal_obj.edges,
        }
    else:
        if not args.proposal or not args.proposal.exists():
            raise SystemExit("--proposal is required when not using --from-md")
            proposal_payload = _load_proposal_data(args.proposal)

    try:
        canonical = _graph_from_log(args.log)
    except FileNotFoundError:
        canonical = BackboneGraph()
    try:
        result = plan_bundle_acceptance(
            proposal_from_dict(proposal_payload),
            canonical,
            actor=args.actor,
            context=args.context,
            timestamp=None,
        )
    except ValueError as exc:
        raise SystemExit(f"invalid proposal: {exc}") from exc

    for msg in result.messages:
        print(f"{msg.level}: {msg.text}")

    if not result.valid:
        return 1

    bundle_payload = proposal_payload.get("bundle") if isinstance(proposal_payload, dict) else None
    if args.bundle_out and isinstance(bundle_payload, dict):
        args.bundle_out.parent.mkdir(parents=True, exist_ok=True)
        args.bundle_out.write_text(yaml.safe_dump(bundle_payload), encoding="utf-8")
        print(f"wrote bundle header to {args.bundle_out}")

    if args.apply:
        append_events(args.log, result.events)
        print(f"appended {len(result.events)} event(s) to {args.log}")
        if args.snapshot:
            graph = _graph_from_log(args.log)
            save_snapshot(graph, args.snapshot)
            print(f"wrote snapshot to {args.snapshot}")
    else:
        for event in result.events:
            print(json.dumps(event, ensure_ascii=False))
    return 0


def _handle_bundle_sublog(args: argparse.Namespace) -> int:
    from rhizome.bundles import load_bundle, bundle_to_event_sublog

    bundle = load_bundle(args.bundle)
    # Resolve any human-friendly node names in the bundle to canonical IDs.
    resolved_nodes: list[str] = []
    for identifier in bundle.nodes:
        try:
            node = _resolve_node(
                identifier,
                args.nodes_dir,
                allow_prefix=args.allow_prefix,
                allow_prompt=args.prompt,
            )
            resolved_nodes.append(node.id)
        except SystemExit:
            # If resolution fails, keep the original identifier to allow pure-ID bundles.
            resolved_nodes.append(identifier)
    bundle.nodes = resolved_nodes
    sublog = bundle_to_event_sublog(bundle, args.log)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8") as f:
        for event in sublog:
            f.write(json.dumps(event.to_dict(), ensure_ascii=False))
            f.write("\n")
    print(f"wrote {len(sublog)} events to {args.out}")
    return 0


def _handle_flow_build(args: argparse.Namespace) -> int:
    from rhizome.flows.simple_flow import build_flow

    build_flow(args.spec, args.out)
    print(f"built flow to {args.out}")
    return 0


def _handle_edit(args: argparse.Namespace) -> int:
    nodes_dir: Path = args.nodes_dir
    log_path: Path = args.log
    node = _resolve_node(args.name, nodes_dir, allow_prefix=args.allow_prefix, allow_prompt=args.prompt)
    path = _node_path(nodes_dir, node.name or node.id)

    if args.from_body:
        if not args.from_body.exists():
            raise SystemExit(f"body file not found: {args.from_body}")
        updated = load_node(path)
        updated.body = BodySection(format="markdown", content=args.from_body.read_text(encoding="utf-8"))
        updated.meta.modified = _now_iso()
        try:
            dump_node(updated, path)
        except OSError as exc:
            raise SystemExit(f"failed to write node file {path}: {exc}") from exc
        try:
            _append_event(log_path, "node_updated", {"prior_id": node.id, "node": _node_to_mapping(updated)})
        except OSError as exc:
            raise SystemExit(f"failed to append event to {log_path}: {exc}") from exc
        print(path)
        return 0

    editor = os.environ.get("EDITOR", "vi")
    cmd = f"{editor} {shlex.quote(str(path))}"
    print(cmd)
    return os.system(cmd)


def _handle_rename(args: argparse.Namespace) -> int:
    nodes_dir: Path = args.nodes_dir
    log_path: Path = args.log
    _ensure_dirs(nodes_dir)

    node = _resolve_node(args.name, nodes_dir, allow_prefix=args.allow_prefix, allow_prompt=args.prompt)
    old_path = _node_path(nodes_dir, node.name or node.id)

    new_name = args.new_name.strip()
    if not new_name:
        raise SystemExit("new name cannot be empty")
    new_path = _node_path(nodes_dir, new_name)
    if new_path.exists() and new_path != old_path:
        raise SystemExit(f"target path already exists: {new_path}")

    node.name = new_name
    node.meta.modified = _now_iso()
    dump_node(node, new_path)
    if old_path != new_path and old_path.exists():
        old_path.unlink()
    _append_event(log_path, "node_updated", {"prior_id": node.id, "node": _node_to_mapping(node)})
    print(f"renamed {node.id} to {new_name}")
    return 0


def _handle_delete(args: argparse.Namespace) -> int:
    nodes_dir: Path = args.nodes_dir
    log_path: Path = args.log
    _ensure_dirs(nodes_dir)

    node = _resolve_node(args.name, nodes_dir, allow_prefix=args.allow_prefix, allow_prompt=args.prompt)
    path = _node_path(nodes_dir, node.name or node.id)

    # Load current graph from log to identify incident edges (if log exists).
    try:
        graph = _graph_from_log(log_path)
    except FileNotFoundError:
        graph = BackboneGraph()

    incident_edges = [edge for edge in graph.edges.values() if edge.from_id == node.id or edge.to_id == node.id]
    if incident_edges and not args.force:
        print(
            f"refusing to delete {node.name or node.id}: {len(incident_edges)} incident edge(s); "
            "rerun with --force to remove",
            file=sys.stderr,
        )
        return 1
    for edge in incident_edges:
        _append_event(log_path, "edge_deleted", {"id": edge.id})
    _append_event(log_path, "node_deleted", {"id": node.id})

    if path.exists():
        path.unlink()
    print(f"deleted {node.id} ({node.name or node.id}) and {len(incident_edges)} edge(s)")
    return 0


def _graph_from_log(log_path: Path) -> BackboneGraph:
    graph = BackboneGraph()
    events = replay_events(log_path)
    return reduce_events(graph, events)


def _handle_graph_view(args: argparse.Namespace) -> int:
    if args.snapshot is None and args.log is None:
        raise SystemExit("graph view requires --snapshot or --log")

    if args.snapshot is not None:
        graph = load_snapshot(args.snapshot)
    else:
        graph = _graph_from_log(args.log)

    output = view_graph_dot(graph) if args.format == "dot" else view_graph(graph)
    print(output)
    return 0


def _handle_snapshot_save(args: argparse.Namespace) -> int:
    graph = _graph_from_log(args.log)
    save_snapshot(graph, args.out)
    print(args.out)
    return 0


def _cmd_log_append(log_path: Path) -> int:
    raw = sys.stdin.read()
    if not raw.strip():
        print("no event provided on stdin", file=sys.stderr)
        return 1
    try:
        event = json.loads(raw)
    except json.JSONDecodeError as exc:
        print(f"invalid JSON: {exc}", file=sys.stderr)
        return 1
    append_events(log_path, [event])
    return 0


def _cmd_log_replay(log_path: Path) -> int:
    for entry in replay_events(log_path):
        print(json.dumps(entry.to_dict(), ensure_ascii=False))
    return 0


def _handle_log(args: argparse.Namespace) -> int:
    if args.log_command == "append":
        return _cmd_log_append(args.log)
    if args.log_command == "replay":
        return _cmd_log_replay(args.log)
    raise SystemExit(f"unknown log subcommand: {args.log_command}")


def _add_common_workspace(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--nodes-dir", type=Path, default=Path("nodes"), help="directory to store nodes")
    parser.add_argument("--log", type=Path, default=Path("events.jsonl"), help="event log path")
    parser.add_argument(
        "--prompt",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="prompt to resolve ambiguous names when interactive",
    )


def _add_new(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser]
) -> None:
    new_parser = subparsers.add_parser("new", help="create new nodes")
    _add_common_workspace(new_parser)
    new_sub = new_parser.add_subparsers(dest="node_type", required=True)

    definition = new_sub.add_parser("definition", help="create a definition node")
    definition.add_argument("name", help="human name for the node")

    instance = new_sub.add_parser("instance", help="create an instance node")
    instance.add_argument("name", help="human name for the instance")
    instance.add_argument("--of", dest="definition", required=False, help="definition this instance realizes")

    annotation = new_sub.add_parser("annotation", help="create an annotation node")
    annotation.add_argument("name", help="human name for the annotation")
    annotation.add_argument("--md", dest="markdown", type=Path, required=True, help="markdown file to attach")


def _add_edit(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser]
) -> None:
    edit = subparsers.add_parser("edit", help="edit a node in $EDITOR")
    _add_common_workspace(edit)
    edit.add_argument("name", help="node name or UUID to edit")
    edit.add_argument(
        "--from-body",
        type=Path,
        help="replace node body with content from this file (non-interactive)",
    )


def _add_rename(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser]
) -> None:
    rename = subparsers.add_parser("rename", help="rename a node")
    _add_common_workspace(rename)
    rename.add_argument("name", help="node name or UUID to rename")
    rename.add_argument("new_name", help="new human-readable name for the node")


def _add_delete(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser]
) -> None:
    delete = subparsers.add_parser("delete", help="delete a node and its incident edges")
    _add_common_workspace(delete)
    delete.add_argument("name", help="node name or UUID to delete")
    delete.add_argument(
        "--force",
        action="store_true",
        help="required when deleting nodes that still have incident edges in the current log",
    )


def _add_link(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser]
) -> None:
    link = subparsers.add_parser("link", help="create a semantic edge between nodes")
    _add_common_workspace(link)
    link.add_argument("source", help="source node name or UUID")
    link.add_argument("verb", help="semantic verb, e.g., uses, implements")
    link.add_argument("target", help="target node name or UUID")


def _add_annotate(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser]
) -> None:
    annotate = subparsers.add_parser("annotate", help="attach an annotation to a node")
    _add_common_workspace(annotate)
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
    save.add_argument("--log", type=Path, default=Path("events.jsonl"), help="event log to replay")
    save.add_argument("--out", type=Path, required=True, help="where to write the snapshot JSON")


def _add_log(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    log = subparsers.add_parser("log", help="event log helpers")
    log_sub = log.add_subparsers(dest="log_command", required=True)

    append = log_sub.add_parser("append", help="append a JSON event from stdin")
    append.add_argument("--log", type=Path, default=Path("events.jsonl"), help="event log file")

    replay = log_sub.add_parser("replay", help="replay log to stdout")
    replay.add_argument("--log", type=Path, default=Path("events.jsonl"), help="event log file")


def _add_bundle(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    bundle = subparsers.add_parser("bundle", help="bundle operations")
    _add_common_workspace(bundle)
    bundle_sub = bundle.add_subparsers(dest="bundle_command", required=True)

    accept = bundle_sub.add_parser("accept", help="validate and accept a bundle proposal")
    accept.add_argument("--proposal", type=Path, help="bundle proposal JSON/YAML")
    accept.add_argument("--from-md", type=Path, help="parse markdown into a bundle proposal before acceptance")
    accept.add_argument("--log", type=Path, default=Path("events.jsonl"), help="event log file")
    accept.add_argument("--apply", action="store_true", help="append events if valid")
    accept.add_argument("--actor", help="actor string for emitted events")
    accept.add_argument("--context", help="context string for emitted events")
    accept.add_argument("--snapshot", type=Path, help="write snapshot after applying (requires --apply)")
    accept.add_argument(
        "--bundle-out",
        type=Path,
        help="write the accepted bundle header to YAML for export or sublog operations",
    )

    apply = bundle_sub.add_parser("apply", help="apply a bundle proposal to the graph")
    apply.add_argument("--proposal", type=Path, required=True, help="bundle proposal JSON")

    sublog = bundle_sub.add_parser("sublog", help="filter a log to bundle-related events")
    sublog.add_argument("--bundle", type=Path, required=True, help="bundle YAML to load")
    sublog.add_argument("--log", type=Path, default=Path("events.jsonl"), help="event log to filter")
    sublog.add_argument("--out", type=Path, required=True, help="where to write the sublog JSONL")

    export = bundle_sub.add_parser("export", help="export a bundle to markdown")
    export.add_argument("--bundle", type=Path, required=True, help="bundle YAML to load")
    export.add_argument("--out", type=Path, required=True, help="output markdown file")


def _add_flow(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    flow = subparsers.add_parser("flow", help="flow operations")
    flow_sub = flow.add_subparsers(dest="flow_command", required=True)

    build = flow_sub.add_parser("build", help="instantiate a flow spec")
    build.add_argument("--spec", type=Path, required=True, help="flow spec YAML path")
    build.add_argument("--out", type=Path, required=True, help="output directory for events/artifacts")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="rhizome", description="Rhizome porcelain CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    parser.add_argument(
        "--allow-prefix",
        action=argparse.BooleanOptionalAction,
        default=False,
        help="allow name/ID prefix and suffix matching instead of exact names",
    )

    _add_new(subparsers)
    _add_edit(subparsers)
    _add_rename(subparsers)
    _add_delete(subparsers)
    _add_link(subparsers)
    _add_annotate(subparsers)
    _add_graph(subparsers)
    _add_snapshot(subparsers)
    _add_log(subparsers)
    _add_bundle(subparsers)
    _add_flow(subparsers)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    allow_prefix = args.allow_prefix
    # Propagate global allow_prefix to subcommands unless they set one explicitly.
    for attr in ("allow_prefix",):
        if not hasattr(args, attr):
            setattr(args, attr, allow_prefix)

    if args.command == "new":
        return _handle_new(args)
    if args.command == "link":
        return _handle_link(args)
    if args.command == "annotate":
        return _handle_annotate(args)
    if args.command == "rename":
        return _handle_rename(args)
    if args.command == "delete":
        return _handle_delete(args)
    if args.command == "edit":
        return _handle_edit(args)
    if args.command == "graph":
        if args.graph_command == "view":
            return _handle_graph_view(args)
    if args.command == "snapshot":
        if args.snapshot_command == "save":
            return _handle_snapshot_save(args)
    if args.command == "log":
        return _handle_log(args)
    if args.command == "bundle":
        if args.bundle_command == "accept":
            return _handle_bundle_accept(args)
        if args.bundle_command == "apply":
            return _handle_bundle_apply(args)
        if args.bundle_command == "sublog":
            return _handle_bundle_sublog(args)
        if args.bundle_command == "export":
            return _handle_bundle_export(args)
    if args.command == "flow":
        if args.flow_command == "build":
            return _handle_flow_build(args)
    parser.error(f"unknown command: {args.command}")
    return 1


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
