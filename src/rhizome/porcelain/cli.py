"""Rhizome porcelain CLI wrapping Schema v0 plumbing."""

from __future__ import annotations

import argparse
import os
import shlex
import sys
import yaml
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, Optional, Tuple


import json

from rhizome.bundle_acceptance import plan_bundle_acceptance, proposal_from_dict
from rhizome.conversation.projection import (
    ConversationParseError,
    openai_bundle_events,
    parse_openai_json_bundle,
    project_transcript,
)
from rhizome.cli.annotation import (
    AnnotationAttachmentError,
    AnnotationInput,
    append_annotation_event,
    build_annotation_node,
    persist_annotation,
)
from rhizome.event_log import EventLogEntry, replay_events
from rhizome.graph import BackboneGraph, reduce_events, GraphEdge
from rhizome.ids import random_uuid
from rhizome.nodes import BodySection, Node, dump_node, load_node, node_from_dict
from rhizome.projection.resolve import resolve_node_any
from rhizome.projection.source_tree import CONTENT_MARKER, META_SUFFIX, ORIGIN, plan_source_tree_changes
from rhizome.projection.source_tree_apply import apply_source_tree_events
from rhizome.projection.frontier import (
    load_projection_frontier,
    projection_base_snapshot_path,
    refresh_projection_frontier,
)
from rhizome.projection.response_outline import (
    OutlineFrameNode,
    OutlineNode,
    build_response_outline,
    build_response_outline_frames,
)
from rhizome.projection.response_split import build_response_parts
from rhizome.selection import Selection, SelectionEntry, build_outline_selection, load_selection, save_selection
from rhizome_tui.app import run as run_tui
from rhizome.provenance import PROVENANCE_EDGE_ROLES, ProvenanceEdgeInput, build_provenance_edge_mapping
from rhizome.snapshot import load_snapshot, save_snapshot, snapshot_dict
from rhizome.canonical_snapshot import snapshot_identity
from rhizome.snapshot_resolver import apply_manifest, resolve_snapshot_id
from rhizome.view import view_graph, view_graph_dot
from rhizome.workspace import (
    LEGACY_ROOT_MARKER,
    RHIZOME_EVENT_LOG_NAME,
    RHIZOME_EVENTS_DIR,
    RHIZOME_ROOT_MARKER,
    default_event_log_path,
    resolve_workspace_context,
    workspace_configuration_path,
    write_default_workspace_configuration,
)
from rhizome.tools.recompute import apply_batch

TOOL_NAME = "porcelain_cli"
TOOL_VERSION = "0.1.0"
CONVERSATION_IMPORT_TOOL = "conversation_import"
INGEST_TOOL = "ChatGPT"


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
            **({"projection_hints": node.meta.projection_hints} if getattr(node.meta, "projection_hints", None) else {}),
        },
    }
    if data["name"] is None:
        del data["name"]
    return data


def _append_event(log_path: Path, etype: str, payload: Dict[str, object], *, actor: str | None = None, tool: str = TOOL_NAME) -> None:
    event = {
        "id": random_uuid(),
        "ts": _now_iso(),
        "type": etype,
        "actor": actor or TOOL_NAME,
        "context": None,
        "payload": payload,
        "metadata": {"tool": tool, "version": TOOL_VERSION},
    }
    _apply_events(log_path, [event], actor=event["actor"], tool=tool, version=TOOL_VERSION)


def _apply_events(
    log_path: Path,
    events: Iterable[dict],
    *,
    actor: str | None = None,
    tool: str = TOOL_NAME,
    version: str = TOOL_VERSION,
) -> None:
    context = resolve_workspace_context(log_path)
    if not context.in_jurisdiction:
        anchor = (log_path if log_path.is_dir() else log_path.parent).resolve()
        raise SystemExit(
            f"refused: missing {RHIZOME_ROOT_MARKER} (or {LEGACY_ROOT_MARKER}) under {anchor}"
        )
    stamped: list[dict] = []
    for raw in events:
        event = dict(raw)
        event["actor"] = event.get("actor") or actor or TOOL_NAME
        metadata = event.get("metadata") or {}
        if metadata and not isinstance(metadata, dict):
            raise SystemExit("event metadata must be an object")
        if not isinstance(metadata, dict):
            metadata = {}
        metadata.setdefault("tool", tool)
        metadata.setdefault("version", version)
        event["metadata"] = metadata
        stamped.append(event)

    allowed_actors = [actor] if actor else None
    result = apply_batch(log_path, stamped, preview=False, allowed_actors=allowed_actors, allowed_tools=[tool])
    if result.get("status") != "ok":  # pragma: no cover - guardrail
        raise SystemExit(f"failed to append event(s): {result}")


def _ensure_node_present(log_path: Path, node: Node, *, actor: str | None) -> None:
    """Ensure the given node exists in the log before applying updates."""

    try:
        graph = _graph_from_log(log_path)
    except FileNotFoundError:
        graph = BackboneGraph()
    if node.id in graph.nodes:
        return
    event = {
        "id": random_uuid(),
        "ts": _now_iso(),
        "type": "node_created",
        "actor": actor or TOOL_NAME,
        "context": None,
        "payload": {"node": _node_to_mapping(node)},
    }
    _apply_events(log_path, [event], actor=event["actor"], tool=TOOL_NAME)


def _sanitize_name(name: str) -> str:
    return name.strip().replace(" ", "-")


def _extension_for_format(fmt: str | None) -> str:
    """Map a body format to a default extension."""

    mapping = {
        "markdown": "md",
        "text": "txt",
        "python": "py",
        "notebook": "ipynb",
    }
    if not fmt:
        return "md"
    return mapping.get(fmt, fmt.lstrip("."))


def _node_path(nodes_dir: Path, name: str) -> Path:
    return nodes_dir / f"{_sanitize_name(name)}{META_SUFFIX}"


def _ensure_dirs(nodes_dir: Path) -> None:
    nodes_dir.mkdir(parents=True, exist_ok=True)


def _resolve_log_path(log_path: Path | None, *, anchor: Path | None = None) -> Path:
    if log_path is not None:
        return log_path
    context = resolve_workspace_context(anchor or Path.cwd())
    if context.root_path is None:
        return (anchor or Path.cwd()) / RHIZOME_ROOT_MARKER / RHIZOME_EVENTS_DIR / RHIZOME_EVENT_LOG_NAME
    return default_event_log_path(context.root_path)


def _infer_conversation_source(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in {".json"}:
        return "json"
    if suffix in {".md", ".markdown", ".txt"}:
        return "md"
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise SystemExit(str(exc)) from exc
    stripped = text.lstrip()
    if stripped.startswith("{") or stripped.startswith("["):
        return "json"
    return "md"

def _add_actor_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--actor", help="actor string for emitted events")
    parser.add_argument("--context", help="context string for emitted events")


def _index_nodes(nodes_dir: Path) -> Tuple[Dict[str, Node], Dict[str, Node], Dict[str, Node], Dict[str, Node]]:
    by_id: Dict[str, Node] = {}
    by_name: Dict[str, Node] = {}
    by_name_lower: Dict[str, Node] = {}
    by_projection_uuid: Dict[str, Node] = {}
    if not nodes_dir.exists():
        return by_id, by_name, by_name_lower, by_projection_uuid
    meta_files = sorted(nodes_dir.glob(f"*{META_SUFFIX}"))
    file_iterable = meta_files if meta_files else sorted(nodes_dir.glob("*.yaml"))
    for path in file_iterable:
        node = load_node(path)
        anchor = path.name[: -len(META_SUFFIX)] if path.name.endswith(META_SUFFIX) else path.stem
        content, fmt = _load_content_for_anchor(path.parent, anchor)
        if content is not None:
            node.body.content = content
            if fmt:
                node.body.format = fmt
        by_id[node.id] = node
        if node.name:
            by_name[node.name] = node
            by_name_lower[node.name.lower()] = node
        if node.meta.projection_hints and node.meta.projection_hints.get("uuid"):
            by_projection_uuid[node.meta.projection_hints["uuid"]] = node  # type: ignore[index]
    return by_id, by_name, by_name_lower, by_projection_uuid


def _write_content_files(node: Node, *, nodes_dir: Path, anchor: str) -> None:
    """Write content files for a node, replacing any prior content files for the anchor."""

    content = node.body.content
    for stale in nodes_dir.glob(f"{anchor}{CONTENT_MARKER}*"):
        stale.unlink(missing_ok=True)

    if isinstance(content, dict):
        for filename, text in content.items():
            out_path = nodes_dir / filename
            out_path.write_text(str(text), encoding="utf-8")
        return

    ext = _extension_for_format(node.body.format)
    content_path = nodes_dir / f"{anchor}{CONTENT_MARKER}{ext}"
    content_path.write_text(str(content), encoding="utf-8")


def _load_content_for_anchor(nodes_dir: Path, anchor: str) -> Tuple[object | None, str | None]:
    """Load paired content files for an anchor."""

    content_files = sorted(nodes_dir.glob(f"{anchor}{CONTENT_MARKER}*"))
    if not content_files:
        return None, None
    if len(content_files) == 1:
        path = content_files[0]
        return path.read_text(encoding="utf-8"), path.suffix.lstrip(".")
    aggregated = {p.name: p.read_text(encoding="utf-8") for p in content_files}
    # Use the first extension to preserve format hints where possible.
    fmt = content_files[0].suffix.lstrip(".") if content_files[0].suffix else None
    return aggregated, fmt


def _remove_content_files(nodes_dir: Path, anchor: str) -> None:
    for path in nodes_dir.glob(f"{anchor}{CONTENT_MARKER}*"):
        path.unlink(missing_ok=True)


def _write_paired_node(node: Node, *, nodes_dir: Path, path: Path | None = None) -> Path:
    """Write a node as paired metadata + content files."""

    meta_path = path or _node_path(nodes_dir, node.name or node.id)
    meta_path.parent.mkdir(parents=True, exist_ok=True)

    meta_only = Node(
        type=node.type,
        id=node.id,
        name=node.name,
        semantic=node.semantic,
        body=BodySection(format=node.body.format, content=""),
        meta=node.meta,
    )
    dump_node(meta_only, meta_path)
    anchor = meta_path.name[: -len(META_SUFFIX)]
    _write_content_files(node, nodes_dir=meta_path.parent, anchor=anchor)
    return meta_path


def _refresh_source_tree_hints(node: Node, *, nodes_dir: Path, path: Path) -> None:
    """Align projection hints/tags to a file path while preserving UUID identity."""

    workspace = nodes_dir.parent
    rel_path = path.relative_to(workspace).as_posix()
    anchor = path.name[: -len(META_SUFFIX)] if path.name.endswith(META_SUFFIX) else path.stem

    hints = dict(getattr(node.meta, "projection_hints", {}) or {})
    uuid = hints.get("uuid") or node.id
    hints.update(
        {
            "source": ORIGIN,
            "path": rel_path,
            "anchor": anchor,
            "slug": anchor,
        }
    )
    if uuid:
        hints["uuid"] = uuid
    node.meta.projection_hints = hints or None

    tags = set(node.meta.tags)
    tags.add("projection:source_tree")
    node.meta.tags = sorted(tags)


def _resolve_node(
    identifier: str, nodes_dir: Path, *, allow_prefix: bool = True, allow_prompt: bool = True
) -> Node:
    by_id, by_name, by_name_lower, by_projection_uuid = _index_nodes(nodes_dir)

    ident_lower = identifier.lower()
    name_matches = [node for node in by_id.values() if (node.name or "").lower() == ident_lower]
    found = resolve_node_any(
        identifier,
        by_id=by_id,
        by_name=by_name,
        by_name_lower=by_name_lower,
        by_uuid=by_projection_uuid,
        allow_prefix=allow_prefix,
    )
    is_exact_identifier = (
        identifier in by_id
        or identifier in by_name
        or ident_lower in by_name_lower
        or identifier in by_projection_uuid
    )
    if found and is_exact_identifier and len(name_matches) <= 1:
        return found

    def _add_unique(seq: list[Node], nodes: Iterable[Node]) -> None:
        for node in nodes:
            if node not in seq:
                seq.append(node)

    candidates: list[Node] = []
    if len(name_matches) > 1:
        _add_unique(candidates, name_matches)
    if allow_prefix:
        _add_unique(
            candidates,
            (node for uuid_val, node in by_projection_uuid.items() if uuid_val.lower().startswith(ident_lower)),
        )
        _add_unique(
            candidates,
            (node for node_id, node in by_id.items() if node_id.lower().startswith(ident_lower)),
        )
        _add_unique(
            candidates, (node for name, node in by_name.items() if name.lower().startswith(ident_lower))
        )
        _add_unique(
            candidates, (node for name, node in by_name.items() if name.lower().endswith(ident_lower))
        )
        _add_unique(
            candidates, (node for name, node in by_name_lower.items() if name.startswith(ident_lower))
        )

    if len(candidates) == 1:
        return candidates[0]
    def _format_hint(node: Node) -> str:
        hints = getattr(node.meta, "projection_hints", {}) or {}
        parts = []
        if isinstance(hints, dict):
            if hints.get("anchor"):
                parts.append(f"anchor={hints['anchor']}")
            if hints.get("uuid"):
                parts.append(f"uuid={hints['uuid']}")
            if hints.get("path"):
                parts.append(f"path={hints['path']}")
        hint_str = f" ({'; '.join(parts)})" if parts else ""
        return f"{node.name or node.id}{hint_str}"

    if candidates:
        options = sorted(candidates, key=lambda n: (n.name or n.id))
        names = ", ".join(_format_hint(n) for n in options)
        if allow_prompt and sys.stdin.isatty():
            print(f"Ambiguous node '{identifier}'. Options:")
            for idx, node in enumerate(options, start=1):
                print(f"{idx}) {_format_hint(node)}")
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


def _load_annotation_body(args: argparse.Namespace) -> str:
    if args.body is not None:
        body_content = args.body
    elif args.body_file:
        if not args.body_file.exists():
            raise SystemExit(f"body file not found: {args.body_file}")
        body_content = args.body_file.read_text(encoding="utf-8")
    else:
        raise SystemExit("append-annotation requires --body or --body-file")

    if not body_content.strip():
        raise SystemExit("annotation body cannot be empty")
    return body_content


def _projection_hints_from_args(args: argparse.Namespace) -> Dict[str, str]:
    hints = {
        "source": args.projection_source,
        "path": args.projection_path,
        "anchor": args.projection_anchor,
        "slug": args.projection_slug,
        "uuid": args.projection_uuid,
    }
    return {k: v for k, v in hints.items() if v is not None and str(v).strip()}


def _order_from_args(args: argparse.Namespace) -> Dict[str, object]:
    order: Dict[str, object] = {}
    if args.order_position is not None:
        order["position"] = args.order_position
    if args.order_key:
        order["key"] = args.order_key
    return order


def _handle_append_annotation(args: argparse.Namespace) -> int:
    nodes_dir: Path = args.nodes_dir
    log_path: Path = _resolve_log_path(args.log)
    _ensure_dirs(nodes_dir)

    target = _resolve_node(args.target, nodes_dir, allow_prefix=args.allow_prefix, allow_prompt=args.prompt)

    body_content = _load_annotation_body(args)
    projection_hints = _projection_hints_from_args(args)
    order = _order_from_args(args) or None
    ts = _now_iso()

    params = AnnotationInput(
        target_id=target.id,
        target_type=target.type,
        body_format=args.format,
        body_content=body_content,
        name=args.name,
        attachment_role=args.attachment_role,
        attachment_path=args.path,
        annotation_role=args.annotation_role,
        state=args.state,
        thread=args.thread,
        tags=args.tag,
        projection_hints=projection_hints or None,
        order=order,
        created_ts=ts,
    )
    try:
        annotation = build_annotation_node(params)
    except AnnotationAttachmentError as exc:
        raise SystemExit(str(exc)) from exc

    try:
        path = persist_annotation(nodes_dir, annotation)
    except AnnotationAttachmentError as exc:
        raise SystemExit(str(exc)) from exc

    append_annotation_event(log_path, annotation, actor=args.actor, context=args.context, ts=ts)
    print(f"annotation {annotation.id} -> {target.name or target.id}")
    print(path)
    return 0


def _handle_link(args: argparse.Namespace) -> int:
    nodes_dir: Path = args.nodes_dir
    log_path: Path = _resolve_log_path(args.log)
    _ensure_dirs(nodes_dir)
    source = _resolve_node(args.source, nodes_dir, allow_prefix=args.allow_prefix, allow_prompt=args.prompt)
    target = _resolve_node(args.target, nodes_dir, allow_prefix=args.allow_prefix, allow_prompt=args.prompt)

    graph = _graph_from_log(log_path)

    role = args.verb.strip()
    # Check for duplicate edges
    for edge in graph.edges.values():
        if edge.from_id == source.id and edge.to_id == target.id and edge.role == role:
            raise SystemExit(f"duplicate edge already exists from {source.name or source.id} to {target.name or target.id} with role {args.verb}")

    edge_type = "annotation" if role in PROVENANCE_EDGE_ROLES else "semantic"
    new_edge = GraphEdge(
        id=random_uuid(),
        type=edge_type,
        from_id=source.id,
        to_id=target.id,
        role=role,
    )

    try:
        from rhizome.graph import _ensure_no_semantic_cycle
        if new_edge.type == "semantic":
            _ensure_no_semantic_cycle(graph, new_edge.from_id, new_edge.to_id)
    except ValueError as e:
        raise SystemExit(
            f"linking {source.name or source.id} to {target.name or target.id} would create a cycle or is otherwise invalid: {e}"
        ) from e

    if edge_type == "annotation" and role in PROVENANCE_EDGE_ROLES:
        edge = build_provenance_edge_mapping(
            ProvenanceEdgeInput(
                edge_id=new_edge.id,
                from_id=new_edge.from_id,
                to_id=new_edge.to_id,
                role=role,
                meta={"tags": ["provenance:porcelain"]},
            )
        )
    else:
        edge = {
            "id": new_edge.id,
            "type": new_edge.type,
            "from": new_edge.from_id,
            "to": new_edge.to_id,
            "role": new_edge.role,
        }
    _append_event(log_path, "edge_created", {"edge": edge}, actor=getattr(args, "actor", None))
    print(f"linked {source.name or source.id} {args.verb} {target.name or target.id}")
    return 0
 
 
def _add_append_annotation(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser]
) -> None:
    annotate = subparsers.add_parser("append-annotation", help="attach an annotation to a node")
    _add_common_workspace(annotate)
    annotate.add_argument("target", help="target node name or UUID")
    annotate.add_argument("--name", help="annotation name")
    body_group = annotate.add_mutually_exclusive_group(required=True)
    body_group.add_argument("--body", help="annotation body content (inline)")
    body_group.add_argument("--body-file", type=Path, help="annotation body content from a file")
    annotate.add_argument("--format", default="markdown", help="annotation body format (default: markdown)")
    annotate.add_argument("--attachment-role", help="role for the attachment edge (e.g., comment, review)")
    annotate.add_argument("--path", help="attachment path within the target (e.g., anchor or projection path)")
    annotate.add_argument("--annotation-role", help="annotation-level role metadata (e.g., comment, hint, review)")
    annotate.add_argument("--state", help="annotation state (e.g., draft, resolved)")
    annotate.add_argument("--thread", help="thread identifier for grouping annotations")
    annotate.add_argument("--tag", action="append", help="additional tag to include on the annotation")
    annotate.add_argument("--order-position", type=int, help="deterministic ordering position")
    annotate.add_argument("--order-key", help="deterministic ordering key")
    annotate.add_argument("--projection-source", help="projection source hint for the annotation")
    annotate.add_argument("--projection-path", help="projection path hint for the annotation")
    annotate.add_argument("--projection-anchor", help="projection anchor hint for the annotation")
    annotate.add_argument("--projection-slug", help="projection slug hint for the annotation")
    annotate.add_argument("--projection-uuid", help="projection UUID hint for the annotation")
    annotate.add_argument("--actor", help="actor string for emitted events")
    annotate.add_argument("--context", help="context string for emitted events")
 
 



def _handle_bundle_export(args: argparse.Namespace) -> int:
    from rhizome.bundles import load_bundle

    nodes_dir: Path = args.nodes_dir
    _ensure_dirs(nodes_dir)

    bundle = load_bundle(args.bundle)

    log_path = _resolve_log_path(args.log)
    graph = _graph_from_log(log_path)

    # Load all nodes in the bundle, prefer on-disk nodes and fall back to graph state (projection uuid-aware).
    nodes: Dict[str, Node] = {}
    by_id, by_name, by_name_lower, by_projection_uuid = _index_nodes(nodes_dir)
    for node_id in bundle.nodes:
        loaded = resolve_node_any(
            node_id, by_id=by_id, by_name=by_name, by_name_lower=by_name_lower, by_uuid=by_projection_uuid
        )
        if loaded is None and node_id in graph.nodes:
            loaded = graph.nodes[node_id]
        if loaded is None:
            print(f"warning: node {node_id} not found on disk or in graph", file=sys.stderr)
            continue
        nodes[loaded.id] = loaded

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
    def get_children(parent_id: str) -> list[str]:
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
    nodes_dir: Path = args.nodes_dir.resolve()
    log_path: Path = _resolve_log_path(args.log, anchor=nodes_dir).resolve()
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
        canonical = _graph_from_log(log_path)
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
        _ensure_dirs(nodes_dir)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        tmp_log_fd, tmp_log_name = tempfile.mkstemp(
            dir=log_path.parent if log_path.parent.exists() else Path("."),
            prefix=f"{log_path.name}.tmp.",
        )
        os.close(tmp_log_fd)
        tmp_log_path = Path(tmp_log_name)
        try:
            if log_path.exists():
                shutil.copy2(log_path, tmp_log_path)
            _apply_events(tmp_log_path, result.events, actor=args.actor, tool=TOOL_NAME)

            tmp_log_path.replace(log_path)
        finally:
            if tmp_log_path.exists():
                try:
                    tmp_log_path.unlink()
                except OSError:
                    pass

        for node_data in proposal_payload.get("nodes", []):
            node = node_from_dict(node_data)
            _write_paired_node(node, nodes_dir=nodes_dir)

        wrote_nodes = len(proposal_payload.get("nodes", []))
        print(f"appended {len(result.events)} event(s) to {log_path} and wrote {wrote_nodes} node(s)")
        if args.snapshot:
            graph = _graph_from_log(log_path)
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
    log_path = _resolve_log_path(args.log)
    sublog = bundle_to_event_sublog(bundle, log_path)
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
    nodes_dir: Path = args.nodes_dir.resolve()
    log_path: Path = _resolve_log_path(args.log, anchor=nodes_dir).resolve()
    node = _resolve_node(args.name, nodes_dir, allow_prefix=args.allow_prefix, allow_prompt=args.prompt)
    path = _node_path(nodes_dir, node.name or node.id)
    _ensure_node_present(log_path, node, actor=getattr(args, "actor", None))
    original_content = path.read_text(encoding="utf-8") if path.exists() else ""
    temp_node_path: Path | None = None
    if path.exists() and not os.access(path, os.W_OK):
        raise SystemExit(f"failed to write node file {path}: permission denied")

    if args.from_body:
        if not args.from_body.exists():
            raise SystemExit(f"body file not found: {args.from_body}")
        new_body_content = args.from_body.read_text(encoding="utf-8")
        updated = load_node(path)
        updated.body = BodySection(format="markdown", content=new_body_content)
    else:
        editor = os.environ.get("EDITOR", "vi")
        with tempfile.NamedTemporaryFile(
            mode="w", delete=False, dir=path.parent, prefix=path.stem, suffix=path.suffix
        ) as tmp_file:
            temp_node_path = Path(tmp_file.name)
            if path.exists():
                temp_node_path.write_text(path.read_text(encoding="utf-8"), encoding="utf-8")
        cmd = f"{editor} {shlex.quote(str(temp_node_path))}"
        print(cmd)
        result = os.system(cmd)
        if result != 0:
            temp_node_path.unlink(missing_ok=True)
            raise SystemExit(f"editor command failed: {cmd}")
        updated = load_node(temp_node_path)

    new_content = yaml.safe_dump(
        _node_to_mapping(updated), sort_keys=False, allow_unicode=True, default_flow_style=False
    )
    if original_content == new_content:
        if temp_node_path:
            temp_node_path.unlink(missing_ok=True)
        if not args.from_body:
            print("no changes detected, skipping event and file write")
        return 0

    updated.meta.modified = _now_iso()
    _refresh_source_tree_hints(updated, nodes_dir=nodes_dir, path=path)

    log_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_log_path = log_path.parent / f"{log_path.name}.tmp"
    try:
        if log_path.exists():
            shutil.copy2(log_path, tmp_log_path)
        event = {
            "id": random_uuid(),
            "ts": _now_iso(),
            "type": "node_updated",
            "actor": getattr(args, "actor", None) or TOOL_NAME,
            "context": None,
            "payload": {"prior_id": node.id, "node": _node_to_mapping(updated)},
        }
        _apply_events(tmp_log_path, [event], actor=event["actor"], tool=TOOL_NAME)
        tmp_log_path.replace(log_path)
    finally:
        tmp_log_path.unlink(missing_ok=True)

    _write_paired_node(updated, nodes_dir=nodes_dir, path=path)

    if temp_node_path:
        temp_node_path.unlink(missing_ok=True)
    print(path)
    return 0


def _handle_rename(args: argparse.Namespace) -> int:
    nodes_dir: Path = args.nodes_dir
    log_path: Path = _resolve_log_path(args.log)
    _ensure_dirs(nodes_dir)

    node = _resolve_node(args.name, nodes_dir, allow_prefix=args.allow_prefix, allow_prompt=args.prompt)
    old_path = _node_path(nodes_dir, node.name or node.id)
    old_anchor = old_path.name[: -len(META_SUFFIX)]
    _ensure_node_present(log_path, node, actor=getattr(args, "actor", None))

    new_name = args.new_name.strip()
    if not new_name:
        raise SystemExit("new name cannot be empty")
    new_path = _node_path(nodes_dir, new_name)
    if new_path.exists() and new_path != old_path:
        raise SystemExit(f"target path already exists: {new_path}")

    existing_content, inferred_fmt = _load_content_for_anchor(nodes_dir, old_anchor)
    if existing_content is not None:
        node.body.content = existing_content
        if inferred_fmt:
            node.body.format = inferred_fmt

    node.name = new_name
    node.meta.modified = _now_iso()
    _refresh_source_tree_hints(node, nodes_dir=nodes_dir, path=new_path)
    if old_path != new_path:
        _remove_content_files(nodes_dir, old_anchor)
        if old_path.exists():
            old_path.unlink()
    _write_paired_node(node, nodes_dir=nodes_dir, path=new_path)
    _append_event(log_path, "node_updated", {"prior_id": node.id, "node": _node_to_mapping(node)}, actor=getattr(args, "actor", None))
    print(f"renamed {node.id} to {new_name}")
    return 0


def _handle_delete(args: argparse.Namespace) -> int:
    nodes_dir: Path = args.nodes_dir
    log_path: Path = _resolve_log_path(args.log)
    _ensure_dirs(nodes_dir)

    node = _resolve_node(args.name, nodes_dir, allow_prefix=args.allow_prefix, allow_prompt=args.prompt)
    path = _node_path(nodes_dir, node.name or node.id)
    anchor = path.name[: -len(META_SUFFIX)]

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
        _append_event(log_path, "edge_deleted", {"id": edge.id}, actor=getattr(args, "actor", None))
    _append_event(log_path, "node_deleted", {"id": node.id}, actor=getattr(args, "actor", None))

    if path.exists():
        path.unlink()
    _remove_content_files(nodes_dir, anchor)
    print(f"deleted {node.id} ({node.name or node.id}) and {len(incident_edges)} edge(s)")
    return 0


def _graph_from_log(log_path: Path) -> BackboneGraph:
    graph = BackboneGraph()
    events = replay_events(log_path)
    return reduce_events(graph, events)


def _load_canonical(log_path: Path) -> BackboneGraph:
    try:
        return _graph_from_log(log_path)
    except FileNotFoundError:
        return BackboneGraph()


def _handle_graph_view(args: argparse.Namespace) -> int:
    if args.snapshot is None and args.log is None:
        raise SystemExit("graph view requires --snapshot or --log")

    if args.snapshot is not None:
        graph = load_snapshot(args.snapshot)
    else:
        log_path = _resolve_log_path(args.log)
        graph = _graph_from_log(log_path)

    output = view_graph_dot(graph) if args.format == "dot" else view_graph(graph)
    print(output)
    return 0


def _handle_snapshot_save(args: argparse.Namespace) -> int:
    log_path = _resolve_log_path(args.log)
    graph = _graph_from_log(log_path)
    save_snapshot(graph, args.out)
    ident = snapshot_identity(snapshot_dict(graph))
    resolved_id = _resolve_snapshot_id_if_manifest(ident["snapshot_id"], args.rewrite_manifest)
    print(args.out)
    print(f"SnapshotId: {ident['snapshot_id']}")
    if resolved_id != ident["snapshot_id"]:
        print(f"Resolved SnapshotId: {resolved_id}")
    return 0


def _handle_projection_source_tree(args: argparse.Namespace) -> int:
    nodes_dir: Path = args.nodes_dir
    log_path: Path = _resolve_log_path(args.log)
    nodes_context = resolve_workspace_context(nodes_dir)
    if not nodes_context.in_jurisdiction:
        raise SystemExit(f"refused: {nodes_context.reason.value}")
    log_context = resolve_workspace_context(log_path)
    if not log_context.in_jurisdiction:
        raise SystemExit(f"refused: {log_context.reason.value}")
    if nodes_context.root_path != log_context.root_path:
        raise SystemExit("refused: workspace_boundary")

    nodes_dir.mkdir(parents=True, exist_ok=True)

    canonical = _load_canonical(log_path)
    try:
        events = plan_source_tree_changes(
            nodes_dir,
            canonical,
            timestamp=args.timestamp,
            actor=args.actor,
            context=args.context,
        )
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc

    if not args.apply:
        if args.format == "json":
            print(json.dumps(events, indent=2, ensure_ascii=False))
        else:
            print(f"{len(events)} event(s) planned")
        return 0

    if not events:
        print("no source-tree changes detected")
        return 0

    privileged_mode = None
    if args.repair:
        privileged_mode = "repair"
    elif args.import_mode:
        privileged_mode = "import"

    apply_source_tree_events(
        log_path,
        events,
        actor=args.actor,
        default_actor=TOOL_NAME,
        privileged_mode=privileged_mode,
        tool="source_tree",
        version=TOOL_VERSION,
    )
    canonical = _load_canonical(log_path)
    if nodes_context.root_path:
        base_snapshot = projection_base_snapshot_path(nodes_context.root_path, "source-tree")
        surface_events = plan_source_tree_changes(
            nodes_dir,
            BackboneGraph(),
            timestamp=args.timestamp,
            actor=args.actor,
            context=args.context,
        )
        surface_graph = BackboneGraph()
        reduce_events(surface_graph, [EventLogEntry.from_dict(evt) for evt in surface_events])
        base_snapshot.parent.mkdir(parents=True, exist_ok=True)
        save_snapshot(surface_graph, base_snapshot)
        base_ident = snapshot_identity(snapshot_dict(surface_graph))
        current = load_projection_frontier(nodes_context.root_path, "source-tree")
        refresh_projection_frontier(
            nodes_context.root_path,
            "source-tree",
            log_path,
            carrier_kind=current.carrier_kind if current else None,
            carrier_revision=current.carrier_revision if current else None,
            base_snapshot_id=base_ident["snapshot_id"],
        )
    if args.snapshot:
        save_snapshot(canonical, args.snapshot)
        print(args.snapshot)

    print(f"appended {len(events)} event(s)")
    return 0


def _handle_tui(args: argparse.Namespace) -> int:
    if args.bundle and not (args.log or args.snapshot):
        raise SystemExit("tui --bundle requires --log or --snapshot to provide the base graph")
    log_path = _resolve_log_path(args.log) if args.log is None and args.snapshot is None else args.log
    run_tui(log_path, args.snapshot, args.bundle)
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
    if not isinstance(event, dict):  # pragma: no cover - guardrail
        print("event must be a JSON object", file=sys.stderr)
        return 1
    event["actor"] = event.get("actor") or TOOL_NAME
    _apply_events(log_path, [event], actor=event.get("actor"), tool=TOOL_NAME)
    return 0


def _event_preview(entry: EventLogEntry, *, max_len: int = 80) -> str:
    payload = entry.payload or {}
    content = payload.get("content")
    line = content.splitlines()[0] if isinstance(content, str) and content else ""
    if len(line) > max_len:
        line = line[: max_len - 3] + "..."
    return line


def _event_content(entry: EventLogEntry) -> str:
    payload = entry.payload or {}
    content = payload.get("content")
    return content if isinstance(content, str) else ""


def _cmd_log_recent(log_path: Path, *, limit: int = 10) -> int:
    context = resolve_workspace_context(log_path)
    if not context.in_jurisdiction:
        raise SystemExit(f"refused: {context.reason.value}")
    events = list(replay_events(log_path))
    if not events:
        return 0
    for entry in reversed(events[-limit:]):
        preview = _event_preview(entry)
        if preview:
            print(f"{entry.ts} {entry.type} {preview}")
        else:
            print(f"{entry.ts} {entry.type}")
    return 0


def _cmd_log_replay(log_path: Path) -> int:
    context = resolve_workspace_context(log_path)
    if not context.in_jurisdiction:
        raise SystemExit(f"refused: {context.reason.value}")
    for entry in replay_events(log_path):
        print(json.dumps(entry.to_dict(), ensure_ascii=False))
    return 0


def _cmd_conversation_last(log_path: Path) -> int:
    context = resolve_workspace_context(log_path)
    if not context.in_jurisdiction:
        raise SystemExit(f"refused: {context.reason.value}")
    events = list(replay_events(log_path))
    response = None
    for entry in reversed(events):
        if entry.type == "response_captured":
            response = entry
            break
    if response is None:
        print("no response_captured events found", file=sys.stderr)
        return 1
    prompt = None
    for entry in reversed(events[: events.index(response)]):
        if entry.type == "prompt_captured":
            prompt = entry
            break
    if prompt is None:
        print("no prompt_captured events found", file=sys.stderr)
        return 1

    prompt_text = _event_content(prompt)
    response_text = _event_content(response)

    print("Prompt:")
    print(prompt_text, end="" if prompt_text.endswith("\n") else "\n")
    print("Response:")
    print(response_text, end="" if response_text.endswith("\n") else "\n")
    return 0


def _cmd_projection_response_split(log_path: Path, *, use_last: bool) -> int:
    if not use_last:
        raise SystemExit("response-split requires --last")
    context = resolve_workspace_context(log_path)
    if not context.in_jurisdiction:
        raise SystemExit(f"refused: {context.reason.value}")
    events = list(replay_events(log_path))
    response = None
    for entry in reversed(events):
        if entry.type == "response_captured":
            response = entry
            break
    if response is None:
        print("no response_captured events found", file=sys.stderr)
        return 1
    response_text = _event_content(response)
    parts = [part.to_dict() for part in build_response_parts(response.id, response_text)]
    print(json.dumps(parts, ensure_ascii=False))
    return 0


def _cmd_projection_response_outline(log_path: Path, *, use_last: bool, with_paths: bool) -> int:
    if not use_last:
        raise SystemExit("response-outline requires --last")
    context = resolve_workspace_context(log_path)
    if not context.in_jurisdiction:
        raise SystemExit(f"refused: {context.reason.value}")
    events = list(replay_events(log_path))
    response = None
    for entry in reversed(events):
        if entry.type == "response_captured":
            response = entry
            break
    if response is None:
        print("no response_captured events found", file=sys.stderr)
        return 1
    response_text = _event_content(response)
    root = build_response_outline(response.id, response_text)
    lines = _outline_lines_from_root(root, with_paths=with_paths)
    print("\n".join(line for line in lines).rstrip())
    return 0


def _outline_lines_from_root(root: OutlineNode, *, with_paths: bool) -> list[str]:
    lines: list[str] = []

    def selector_path(path: list[tuple[str, int]]) -> str:
        return "/".join(f"{kind}[{index}]" for kind, index in path)

    def with_path(text: str, path: list[tuple[str, int]]) -> str:
        if not with_paths:
            return text
        return f"{selector_path(path)} {text.lstrip()}"

    def iter_children(node: OutlineNode, path: list[tuple[str, int]]) -> Iterable[tuple[OutlineNode, list[tuple[str, int]]]]:
        counts: dict[str, int] = {}
        for child in node.children:
            counts[child.kind] = counts.get(child.kind, 0) + 1
            yield child, path + [(child.kind, counts[child.kind])]

    def section_heading(section: OutlineNode) -> Optional[str]:
        for child in section.children:
            if child.kind == "heading" and child.payload:
                return child.payload
        return None

    def walk(node: OutlineNode, path: list[tuple[str, int]]) -> None:
        if node.kind == "section":
            if node.level and node.level > 0:
                title = section_heading(node)
                if title:
                    lines.append(with_path(f"{'#' * node.level} {title}", path))
            for child, child_path in iter_children(node, path):
                if child.kind == "heading":
                    continue
                walk(child, child_path)
            if node.level and node.level > 0:
                lines.append("")
            return
        if node.kind == "list":
            lines.append(with_path("- list:", path))
            for child, child_path in iter_children(node, path):
                if child.payload:
                    lines.append(with_path(f"  - item: {child.payload}", child_path))
            return
        if node.payload is not None:
            lines.append(with_path(f"- {node.kind}: {node.payload}", path))
            return
        lines.append(with_path(f"- {node.kind}:", path))
        for child, child_path in iter_children(node, path):
            walk(child, child_path)

    for child, child_path in iter_children(root, []):
        walk(child, child_path)

    return lines


def _latest_response_entry(log_path: Path) -> Optional[EventLogEntry]:
    events = list(replay_events(log_path))
    for entry in reversed(events):
        if entry.type == "response_captured":
            return entry
    return None


def _response_entry_by_id(log_path: Path, response_id: str) -> Optional[EventLogEntry]:
    for entry in replay_events(log_path):
        if entry.id == response_id:
            return entry
    return None


def _cmd_select_outline(
    log_path: Path,
    selector: Optional[str],
    *,
    tree: bool = False,
    preview: bool = False,
    show: bool = False,
) -> int:
    context = resolve_workspace_context(log_path)
    if not context.in_jurisdiction:
        raise SystemExit(f"refused: {context.reason.value}")
    if context.root_path is None:
        raise SystemExit("workspace root missing")
    if tree and preview:
        raise SystemExit("choose either --tree or --preview")
    if show:
        if selector:
            raise SystemExit("selector not allowed with --show")
        selection_dict = load_selection(context.root_path)
        if selection_dict is None:
            raise SystemExit("selection not found")
        selection = _selection_from_dict(selection_dict)
        if tree or preview:
            response_id = selection.response_id
            response = _response_entry_by_id(log_path, response_id)
            if response is None:
                raise SystemExit("response event not found for selection")
            response_text = _event_content(response)
            root = build_response_outline(response.id, response_text)
            if tree:
                print(_render_selection_tree(selection, root))
            else:
                print(_render_selection_preview(selection, root))
        else:
            print(json.dumps(selection_dict, ensure_ascii=False))
        return 0
    if not selector:
        raise SystemExit("selection cannot be empty")
    response = _latest_response_entry(log_path)
    if response is None:
        print("no response_captured events found", file=sys.stderr)
        return 1
    response_text = _event_content(response)
    root = build_response_outline(response.id, response_text)
    try:
        selection = build_outline_selection(response.id, root, selector)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    save_selection(context.root_path, selection)
    if tree:
        print(_render_selection_tree(selection, root))
    elif preview:
        print(_render_selection_preview(selection, root))
    else:
        print(json.dumps(selection.to_dict(), ensure_ascii=False))
    return 0


def _render_selection_tree(selection: Selection, root: OutlineNode) -> str:
    entries = selection.entries
    if not entries:
        return "(empty selection)"
    lines: list[str] = []
    for idx, entry in enumerate(entries, start=1):
        path = entry.path
        node = _find_outline_node(root, path)
        if node is None:
            raise SystemExit("selection path out of range")
        path_label = "/".join(str(step) for step in path) if path else "root"
        lines.append(f"selection[{idx}] {entry.kind} [{path_label}]")
        subtree = _outline_lines_for_node(node, indent="  ")
        if subtree:
            lines.extend(subtree)
        lines.append("")
    return "\n".join(lines).rstrip()


def _render_selection_preview(selection: Selection, root: OutlineNode) -> str:
    entries = selection.entries
    if not entries:
        return "(empty selection)"
    lines: list[str] = []
    for idx, entry in enumerate(entries, start=1):
        path = entry.path
        node = _find_outline_node(root, path)
        if node is None:
            raise SystemExit("selection path out of range")
        path_label = "/".join(str(step) for step in path) if path else "root"
        lines.append(f"selection[{idx}] {entry.kind} [{path_label}]")
        lines.extend(_preview_lines_for_node(node, indent="  "))
        lines.append("")
    return "\n".join(lines).rstrip()


def _preview_lines_for_node(node: OutlineNode, *, indent: str) -> list[str]:
    lines: list[str] = []
    preview_limit = 3
    max_len = 120

    def clip(text: str) -> str:
        if len(text) <= max_len:
            return text
        return f"{text[:max_len - 1]}…"

    def section_heading(section: OutlineNode) -> Optional[str]:
        for child in section.children:
            if child.kind == "heading" and child.payload:
                return child.payload
        return None

    if node.payload is not None:
        lines.append(f"{indent}{clip(node.payload)}")
        return lines
    if node.kind == "section":
        title = section_heading(node)
        if title:
            lines.append(f"{indent}# {clip(title)}")
        children = [child for child in node.children if child.kind != "heading"]
    else:
        children = node.children
    if not children:
        lines.append(f"{indent}(empty)")
        return lines
    for child in children[:preview_limit]:
        if child.payload is not None:
            lines.append(f"{indent}- {child.kind}: {clip(child.payload)}")
        elif child.kind == "section":
            title = section_heading(child)
            if title:
                lines.append(f"{indent}- section: {clip(title)}")
            else:
                lines.append(f"{indent}- section")
        else:
            lines.append(f"{indent}- {child.kind}")
    if len(children) > preview_limit:
        lines.append(f"{indent}… (+{len(children) - preview_limit} more)")
    return lines


def _outline_lines_for_node(node: OutlineNode, *, indent: str) -> list[str]:
    lines: list[str] = []

    def section_heading(section: OutlineNode) -> Optional[str]:
        for child in section.children:
            if child.kind == "heading" and child.payload:
                return child.payload
        return None

    def walk(current: OutlineNode, depth: int) -> None:
        pad = indent * depth
        if current.kind == "section":
            if current.level and current.level > 0:
                title = section_heading(current)
                if title:
                    lines.append(f"{pad}{'#' * current.level} {title}")
            for child in current.children:
                if child.kind == "heading":
                    continue
                walk(child, depth)
            return
        if current.kind == "list":
            lines.append(f"{pad}- list:")
            for child in current.children:
                if child.payload:
                    lines.append(f"{pad}  - item: {child.payload}")
                else:
                    walk(child, depth + 1)
            return
        if current.payload is not None:
            lines.append(f"{pad}- {current.kind}: {current.payload}")
            return
        lines.append(f"{pad}- {current.kind}:")
        for child in current.children:
            walk(child, depth + 1)

    walk(node, 0)
    return lines


def _find_outline_node(root: OutlineNode, path: list[int]) -> Optional[OutlineNode]:
    node = root
    for idx in path:
        if node.payload is not None:
            return None
        if idx < 1 or idx > len(node.children):
            return None
        node = node.children[idx - 1]
    return node


def _selection_from_dict(selection: dict) -> Selection:
    entries = []
    for entry in selection.get("entries", []):
        entries.append(
            SelectionEntry(
                kind=entry.get("kind"),
                path=entry.get("path") or [],
                payload=entry.get("payload"),
            )
        )
    return Selection(
        selector=selection.get("selector") or "",
        response_id=selection.get("response_id") or "",
        entries=entries,
    )


def _render_selection_prompt(selection: dict, question: str) -> str:
    lines = ["Selected content:"]
    entries = selection.get("entries", [])
    if not entries:
        lines.append("- (empty selection)")
    for entry in entries:
        kind = entry.get("kind")
        path = entry.get("path") or []
        payload = entry.get("payload")
        path_label = "/".join(str(idx) for idx in path) if path else "root"
        lines.append(f"- {kind} [{path_label}]:")
        if payload is None:
            lines.append("(expanded)")
        else:
            lines.append(payload)
    lines.append("")
    lines.append("Question:")
    lines.append(question)
    return "\n".join(lines)


def _section_heading(section: OutlineFrameNode) -> Optional[str]:
    for child in section.children:
        if child.kind == "heading" and child.payload:
            return child.payload
    return None


def _append_frame_node(lines: list[str], node: OutlineFrameNode) -> None:
    if node.kind == "section":
        title = _section_heading(node)
        if title:
            lines.extend(["", "Relevant response section:", title])
        for child in node.children:
            if child.kind == "heading":
                continue
            _append_frame_node(lines, child)
        return
    if node.kind == "paragraph" and node.payload:
        lines.append(node.payload)
        return
    if node.kind == "codeblock" and node.payload:
        lines.extend(["", "Code:", node.payload])
        return
    if node.kind == "list":
        lines.append("")
        lines.append("List:")
        for child in node.children:
            if child.payload:
                lines.append(f"- {child.payload}")
        return
    if node.kind == "blockquote" and node.payload:
        lines.extend(["", "Blockquote:", node.payload])
        return
    if node.payload:
        lines.append(node.payload)


def _find_frame_node(root: OutlineFrameNode, path: list[int]) -> Optional[OutlineFrameNode]:
    node = root
    for idx in path:
        if node.payload is not None:
            return None
        if idx < 1 or idx > len(node.children):
            return None
        node = node.children[idx - 1]
    return node


def _ancestor_section(root: OutlineFrameNode, path: list[int]) -> Optional[OutlineFrameNode]:
    node = root
    section = node if node.kind == "section" else None
    for idx in path:
        if node.payload is not None:
            return section
        if idx < 1 or idx > len(node.children):
            return section
        node = node.children[idx - 1]
        if node.kind == "section":
            section = node
    return section


def _find_prompt_and_response(log_path: Path, response_id: str) -> tuple[EventLogEntry, EventLogEntry]:
    events = list(replay_events(log_path))
    response = None
    for entry in events:
        if entry.id == response_id:
            response = entry
            break
    if response is None:
        raise SystemExit("response event not found for selection")
    prompt = None
    for entry in reversed(events[: events.index(response)]):
        if entry.type == "prompt_captured":
            prompt = entry
            break
    if prompt is None:
        raise SystemExit("no prompt_captured events found")
    return prompt, response


def _render_framed_prompt(selection: dict, question: str, *, log_path: Path) -> str:
    entries = selection.get("entries", [])
    if not entries:
        raise SystemExit("selection is empty")
    response_id = selection.get("response_id")
    if not response_id:
        raise SystemExit("selection missing response id")
    prompt_entry, response_entry = _find_prompt_and_response(log_path, response_id)
    response_text = _event_content(response_entry)
    prompt_text = _event_content(prompt_entry)
    lines = ["Original question:", prompt_text.rstrip()]
    root = build_response_outline_frames(response_id, response_text)

    section_entries = [entry for entry in entries if entry.get("kind") == "section"]
    if section_entries:
        for entry in section_entries:
            path = entry.get("path") or []
            node = _find_frame_node(root, path)
            if node is None or node.kind != "section":
                raise SystemExit("selection section path out of range")
            _append_frame_node(lines, node)
    else:
        for entry in entries:
            path = entry.get("path") or []
            node = _find_frame_node(root, path)
            if node is None:
                raise SystemExit("selection path out of range")
            section = _ancestor_section(root, path)
            if section is not None:
                title = _section_heading(section)
                if title:
                    lines.extend(["", "Relevant response section:", title])
            if node.kind == "section":
                _append_frame_node(lines, node)
            else:
                _append_frame_node(lines, node)

    lines.extend(["", "Question:", question])
    return "\n".join(lines)


def _cmd_prompt(question: Optional[str], *, framed: bool = False) -> int:
    context = resolve_workspace_context(Path.cwd())
    if not context.in_jurisdiction:
        raise SystemExit(f"refused: {context.reason.value}")
    if context.root_path is None:
        raise SystemExit("workspace root missing")
    selection = load_selection(context.root_path)
    if selection is None:
        raise SystemExit("selection not found")
    if question is None or not question.strip():
        question = input("Question: ").strip()
    if not question:
        raise SystemExit("question cannot be empty")
    if framed:
        log_path = default_event_log_path(context.root_path)
        print(_render_framed_prompt(selection, question, log_path=log_path))
    else:
        print(_render_selection_prompt(selection, question))
    return 0


def _resolve_snapshot_id_if_manifest(snapshot_id: str, manifest_paths: list[Path]) -> str:
    if not manifest_paths:
        return snapshot_id
    manifests = []
    for path in manifest_paths:
        manifests.extend(apply_manifest(json.loads(path.read_text(encoding="utf-8"))))
    return resolve_snapshot_id(snapshot_id, manifests)


def _handle_log(args: argparse.Namespace) -> int:
    log_path = _resolve_log_path(args.log)
    if args.log_command is None:
        return _cmd_log_recent(log_path)
    if args.log_command == "append":
        return _cmd_log_append(log_path)
    if args.log_command == "replay":
        return _cmd_log_replay(log_path)
    raise SystemExit(f"unknown log subcommand: {args.log_command}")


def _handle_ingest(args: argparse.Namespace) -> int:
    log_path = _resolve_log_path(args.log)
    context = resolve_workspace_context(log_path)
    if not context.in_jurisdiction:
        anchor = (log_path if log_path.is_dir() else log_path.parent).resolve()
        raise SystemExit(
            f"refused: missing {RHIZOME_ROOT_MARKER} (or {LEGACY_ROOT_MARKER}) under {anchor}"
        )
    raw = sys.stdin.read()
    etype = "prompt_captured" if args.ingest_command == "prompt" else "response_captured"
    event = {
        "id": random_uuid(),
        "ts": _now_iso(),
        "type": etype,
        "actor": args.actor or TOOL_NAME,
        "context": None,
        "payload": {"content": raw},
        "metadata": {"tool": INGEST_TOOL},
    }
    _apply_events(log_path, [event], actor=event["actor"], tool=INGEST_TOOL, version=TOOL_VERSION)
    return 0


def _cmd_import_conversation(args: argparse.Namespace) -> int:
    log_path = _resolve_log_path(args.log)

    source_path: Path | None = None
    source_kind: str | None = None
    if args.json is not None:
        source_path = args.json
        source_kind = "json"
    elif args.md is not None:
        source_path = args.md
        source_kind = "md"
    elif args.path is not None:
        source_path = args.path
        source_kind = _infer_conversation_source(source_path)

    if source_path is None or source_kind is None:
        raise SystemExit("missing conversation import path")

    if args.raw_out and source_kind != "json":
        raise SystemExit("--raw-out requires JSON input")

    try:
        if source_kind == "json":
            if args.raw_out:
                args.raw_out.parent.mkdir(parents=True, exist_ok=True)
                args.raw_out.write_text(source_path.read_text(encoding="utf-8"), encoding="utf-8")
            conversations = parse_openai_json_bundle(source_path)
            if len(conversations) > 1:
                print(
                    "diagnostic: detected OpenAI export with "
                    f"{len(conversations)} conversations; importing individually",
                    file=sys.stderr,
                )
            events = openai_bundle_events(conversations)
        else:
            events = project_transcript(source_path, mode="events")
    except ConversationParseError as exc:
        print(f"error: {exc}", file=sys.stderr)
        context = exc.format_context()
        if context:
            print(context, file=sys.stderr)
        return 1

    if args.actor:
        for event in events:
            event["actor"] = args.actor
    _apply_events(log_path, events, actor=args.actor, tool=CONVERSATION_IMPORT_TOOL, version=TOOL_VERSION)
    return 0


def _handle_import(args: argparse.Namespace) -> int:
    if args.import_command == "conversation":
        return _cmd_import_conversation(args)
    raise SystemExit(f"unknown import subcommand: {args.import_command}")


def _handle_init(args: argparse.Namespace) -> int:
    root = args.path.resolve()
    root.mkdir(parents=True, exist_ok=True)
    marker = root / RHIZOME_ROOT_MARKER
    marker.mkdir(parents=True, exist_ok=True)
    readme = marker / "README.md"
    if not readme.exists():
        readme.write_text(
            ".rhizome/\n\n"
            "Rhizome workspace boundary and internal state.\n\n"
            "- Canonical workspace marker\n"
            "- Contents are internal and may evolve\n"
            "- Canon must never depend on contents here\n",
            encoding="utf-8",
        )
    manifest = marker / "manifest.json"
    if not manifest.exists():
        manifest.write_text(
            json.dumps({"format": "rhizome-workspace", "version": 1}, indent=2) + "\n",
            encoding="utf-8",
        )
    if not args.bare:
        config_path = workspace_configuration_path(root)
        if not config_path.exists():
            write_default_workspace_configuration(root)
    (marker / RHIZOME_EVENTS_DIR).mkdir(parents=True, exist_ok=True)
    print(f"initialized Rhizome workspace at {root}")
    return 0


def _help_import_text() -> str:
    return (
        "Import workflows\n"
        "\n"
        "Conversation transcripts\n"
        "  rhizome import conversation path/to/transcript.md\n"
        "  rhizome import conversation path/to/openai_export.json\n"
        "\n"
        "Notes\n"
        "  - Imports append_message events into the workspace log.\n"
        "  - Format is inferred when the input is unambiguous.\n"
        "  - Use --log to target a specific events.jsonl file.\n"
        "  - For structural bundle output, use python -m rhizome.tools.conversation_bundle.\n"
    )


def _handle_help(args: argparse.Namespace, parser: argparse.ArgumentParser) -> int:
    if args.topic is None:
        parser.print_help()
        return 0
    if args.topic == "import":
        print(_help_import_text())
        return 0
    parser.error(f"unknown help topic: {args.topic}")
    return 1


def _add_common_workspace(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--nodes-dir", type=Path, default=Path("nodes"), help="directory to store nodes")
    parser.add_argument(
        "--log",
        type=Path,
        default=None,
        help="event log path (default: .rhizome/events/events.jsonl)",
    )
    parser.add_argument(
        "--prompt",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="prompt to resolve ambiguous names when interactive",
    )


def _handle_init(args: argparse.Namespace) -> int:
    root = args.path.resolve()
    root.mkdir(parents=True, exist_ok=True)
    marker = root / RHIZOME_ROOT_MARKER
    marker.mkdir(parents=True, exist_ok=True)
    readme = marker / "README.md"
    if not readme.exists():
        readme.write_text(
            ".rhizome/\n\n"
            "Rhizome workspace boundary and internal state.\n\n"
            "- Canonical workspace marker\n"
            "- Contents are internal and may evolve\n"
            "- Canon must never depend on contents here\n",
            encoding="utf-8",
        )
    manifest = marker / "manifest.json"
    if not manifest.exists():
        manifest.write_text(
            json.dumps({"format": "rhizome-workspace", "version": 1}, indent=2) + "\n",
            encoding="utf-8",
        )
    if not args.bare:
        config_path = workspace_configuration_path(root)
        if not config_path.exists():
            write_default_workspace_configuration(root)
    (marker / RHIZOME_EVENTS_DIR).mkdir(parents=True, exist_ok=True)
    print(f"initialized Rhizome workspace at {root}")
    return 0





def _add_edit(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser]
) -> None:
    edit = subparsers.add_parser("edit", help="edit a node in $EDITOR")
    _add_common_workspace(edit)
    _add_actor_options(edit)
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
    _add_actor_options(rename)
    rename.add_argument("name", help="node name or UUID to rename")
    rename.add_argument("new_name", help="new human-readable name for the node")


def _add_delete(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser]
) -> None:
    delete = subparsers.add_parser("delete", help="delete a node and its incident edges")
    _add_common_workspace(delete)
    _add_actor_options(delete)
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
    _add_actor_options(link)
    link.add_argument("source", help="source node name or UUID")
    link.add_argument("verb", help="semantic verb, e.g., uses, implements")
    link.add_argument("target", help="target node name or UUID")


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
    save.add_argument("--log", type=Path, default=None, help="event log to replay")
    save.add_argument("--out", type=Path, required=True, help="where to write the snapshot JSON")
    save.add_argument(
        "--rewrite-manifest",
        type=Path,
        action="append",
        default=[],
        help="optional rewrite manifest(s) to resolve SnapshotId",
    )


def _add_log(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    log = subparsers.add_parser("log", help="event log helpers")
    log.add_argument("--log", type=Path, default=None, help="event log file")
    log_sub = log.add_subparsers(dest="log_command", required=False)

    log_sub.add_parser("append", help="append a JSON event from stdin")

    log_sub.add_parser("replay", help="replay log to stdout")


def _add_ingest(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    ingest = subparsers.add_parser("ingest", help="ingest prompt/response from stdin")
    ingest_sub = ingest.add_subparsers(dest="ingest_command", required=True)

    prompt = ingest_sub.add_parser("prompt", help="capture a prompt from stdin")
    prompt.add_argument("--log", type=Path, default=None, help="event log path")
    prompt.add_argument("--actor", help="actor string for emitted events")

    response = ingest_sub.add_parser("response", help="capture a response from stdin")
    response.add_argument("--log", type=Path, default=None, help="event log path")
    response.add_argument("--actor", help="actor string for emitted events")


def _add_init(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    init = subparsers.add_parser("init", help="initialize a Rhizome workspace")
    init.add_argument("path", nargs="?", default=Path("."), type=Path, help="workspace root path")
    init.add_argument(
        "--bare",
        action="store_true",
        help="create boundary marker only (no workspace declaration)",
    )


def _add_help(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    help_p = subparsers.add_parser("help", help="show help for a specific topic")
    help_p.add_argument("topic", nargs="?", choices=["import"], help="topic to describe")


def _add_conversation(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    conversation = subparsers.add_parser("conversation", help="conversation helpers")
    conversation_sub = conversation.add_subparsers(dest="conversation_command", required=True)

    last = conversation_sub.add_parser("last", help="show the most recent prompt/response pair")
    last.add_argument("--log", type=Path, default=None, help="event log path")


def _add_bundle(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    bundle = subparsers.add_parser("bundle", help="bundle operations")
    bundle_sub = bundle.add_subparsers(dest="bundle_command", required=True)

    accept = bundle_sub.add_parser("accept", help="validate and accept a bundle proposal")
    _add_common_workspace(accept)
    accept.add_argument("--proposal", type=Path, help="bundle proposal JSON/YAML")
    accept.add_argument("--from-md", type=Path, help="parse markdown into a bundle proposal before acceptance")
    accept.add_argument("--apply", action="store_true", help="append events if valid")
    accept.add_argument("--actor", help="actor string for emitted events")
    accept.add_argument("--context", help="context string for emitted events")
    accept.add_argument("--snapshot", type=Path, help="write snapshot after applying (requires --apply)")
    accept.add_argument(
        "--bundle-out",
        type=Path,
        help="write the accepted bundle header to YAML for export or sublog operations",
    )

    provenance = bundle_sub.add_parser(
        "provenance",
        aliases=["sublog"],
        help="filter a log to bundle-related events (provenance slice)",
    )
    _add_common_workspace(provenance)
    provenance.add_argument("--bundle", type=Path, required=True, help="bundle YAML to load")
    provenance.add_argument("--out", type=Path, required=True, help="where to write the sublog JSONL")

    export = bundle_sub.add_parser("export", help="export a bundle to markdown")
    _add_common_workspace(export)
    export.add_argument("--bundle", type=Path, required=True, help="bundle YAML to load")
    export.add_argument("--out", type=Path, required=True, help="output markdown file")


def _add_import(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    import_p = subparsers.add_parser("import", help="import external data into the workspace")
    import_sub = import_p.add_subparsers(dest="import_command", required=True)

    conversation = import_sub.add_parser("conversation", help="import a conversation transcript")
    source = conversation.add_mutually_exclusive_group(required=False)
    source.add_argument("--md", type=Path, help="path to transcript markdown")
    source.add_argument("--json", type=Path, help="path to OpenAI transcript JSON")
    conversation.add_argument("path", nargs="?", type=Path, help="path to transcript (markdown or JSON)")
    conversation.add_argument("--log", type=Path, default=None, help="event log path")
    conversation.add_argument("--actor", help="actor string for emitted events")
    conversation.add_argument("--raw-out", type=Path, help="optional path to store the raw JSON export")


def _add_flow(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    flow = subparsers.add_parser("flow", help="flow operations")
    flow_sub = flow.add_subparsers(dest="flow_command", required=True)

    build = flow_sub.add_parser("build", help="instantiate a flow spec")
    build.add_argument("--spec", type=Path, required=True, help="flow spec YAML path")
    build.add_argument("--out", type=Path, required=True, help="output directory for events/artifacts")


def _add_projection(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    projection = subparsers.add_parser("projection", help="projection operations")
    projection_sub = projection.add_subparsers(dest="projection_command", required=True)

    source_tree = projection_sub.add_parser("source-tree", help="reconcile nodes/ files into events")
    _add_common_workspace(source_tree)
    source_tree.add_argument("--format", choices=["text", "json"], default="text", help="dry-run output format")
    source_tree.add_argument("--apply", action="store_true", help="append events (default: dry-run)")
    source_tree.add_argument("--snapshot", type=Path, help="optional snapshot path after apply")
    source_tree.add_argument("--actor", help="actor string for emitted events")
    source_tree.add_argument("--context", help="context string for emitted events")
    source_tree.add_argument("--timestamp", help="optional ISO timestamp override for emitted events")
    privilege_group = source_tree.add_mutually_exclusive_group()
    privilege_group.add_argument("--repair", action="store_true", help="reserved privileged mode (no behavior yet)")
    privilege_group.add_argument("--import", dest="import_mode", action="store_true", help="reserved privileged mode (no behavior yet)")

    response_split = projection_sub.add_parser("response-split", help="split the most recent response into parts")
    response_split.add_argument("--log", type=Path, default=None, help="event log path")
    response_split.add_argument("--last", action="store_true", help="use the most recent response")
    response_outline = projection_sub.add_parser(
        "response-outline", help="outline the most recent response for human reading"
    )
    response_outline.add_argument("--log", type=Path, default=None, help="event log path")
    response_outline.add_argument("--last", action="store_true", help="use the most recent response")
    response_outline.add_argument(
        "--with-paths",
        action="store_true",
        help="include selector paths for each outline entry",
    )


def _add_select(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    select = subparsers.add_parser("select", help="select response outline elements")
    select.add_argument(
        "selector",
        nargs="?",
        help="outline selector (path with optional content predicates, optional outline: prefix)",
    )
    select.add_argument("--log", type=Path, default=None, help="event log path")
    select.add_argument(
        "--show",
        action="store_true",
        help="render the saved selection instead of evaluating a new selector",
    )
    select.add_argument(
        "--tree",
        action="store_true",
        help="render selected entries as outline subtrees",
    )
    select.add_argument(
        "--preview",
        action="store_true",
        help="render selected entries as bounded previews",
    )


def _add_prompt(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    prompt = subparsers.add_parser("prompt", help="render a prompt from selection")
    prompt.add_argument("question", nargs="*", help="question to include in the prompt")
    prompt.add_argument(
        "--framed",
        action="store_true",
        help="include minimal ancestor context for the current selection",
    )


def _add_tui(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    tui = subparsers.add_parser("tui", help="interactive projection viewer")
    tui.add_argument("--log", type=Path, default=None, help="event log path")
    tui.add_argument("--snapshot", type=Path, help="graph snapshot path (task_graph projection)")
    tui.add_argument("--bundle", type=Path, help="bundle to scope the view (requires log or snapshot)")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="rhizome", description="Rhizome porcelain CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    parser.add_argument(
        "--allow-prefix",
        action=argparse.BooleanOptionalAction,
        default=False,
        help="allow name/ID prefix and suffix matching instead of exact names",
    )

    _add_append_annotation(subparsers)
    _add_edit(subparsers)
    _add_rename(subparsers)
    _add_delete(subparsers)
    _add_link(subparsers)
    _add_graph(subparsers)
    _add_snapshot(subparsers)
    _add_log(subparsers)
    _add_ingest(subparsers)
    _add_init(subparsers)
    _add_help(subparsers)
    _add_conversation(subparsers)
    _add_bundle(subparsers)
    _add_import(subparsers)
    _add_flow(subparsers)
    _add_projection(subparsers)
    _add_select(subparsers)
    _add_prompt(subparsers)
    _add_tui(subparsers)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    allow_prefix = args.allow_prefix
    # Propagate global allow_prefix to subcommands unless they set one explicitly.
    for attr in ("allow_prefix",):
        if not hasattr(args, attr):
            setattr(args, attr, allow_prefix)

    if args.command == "append-annotation":
        return _handle_append_annotation(args)
    if args.command == "link":
        return _handle_link(args)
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
    if args.command == "ingest":
        return _handle_ingest(args)
    if args.command == "init":
        return _handle_init(args)
    if args.command == "help":
        return _handle_help(args, parser)
    if args.command == "conversation":
        if args.conversation_command == "last":
            log_path = _resolve_log_path(args.log)
            return _cmd_conversation_last(log_path)
    if args.command == "bundle":
        if args.bundle_command == "accept":
            return _handle_bundle_accept(args)
        if args.bundle_command in ("provenance", "sublog"):
            return _handle_bundle_sublog(args)
        if args.bundle_command == "export":
            return _handle_bundle_export(args)
    if args.command == "import":
        return _handle_import(args)
    if args.command == "flow":
        if args.flow_command == "build":
            return _handle_flow_build(args)
    if args.command == "projection":
        if args.projection_command == "source-tree":
            return _handle_projection_source_tree(args)
        if args.projection_command == "response-split":
            log_path = _resolve_log_path(args.log)
            return _cmd_projection_response_split(log_path, use_last=args.last)
        if args.projection_command == "response-outline":
            log_path = _resolve_log_path(args.log)
            return _cmd_projection_response_outline(log_path, use_last=args.last, with_paths=args.with_paths)
    if args.command == "select":
        log_path = _resolve_log_path(args.log)
        return _cmd_select_outline(
            log_path,
            args.selector,
            tree=args.tree,
            preview=args.preview,
            show=args.show,
        )
    if args.command == "prompt":
        question = " ".join(args.question).strip() if args.question else None
        return _cmd_prompt(question, framed=args.framed)
    if args.command == "tui":
        return _handle_tui(args)
    parser.error(f"unknown command: {args.command}")
    return 1


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
