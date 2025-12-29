"""Source-tree projection planner.

Walks a workspace node directory, normalizes projection identity, derives
structural section/next edges, and emits deterministic events relative to a
canonical graph.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from rhizome.event_log import EventDict
from rhizome.graph import BackboneGraph, GraphEdge
from rhizome.ids import random_uuid
from rhizome.nodes import BodySection, MetaSection, Node, SemanticSection, load_node
from rhizome.projection.identity import anchor_uuid
from rhizome.provenance import build_provenance_edge_mapping, is_provenance_edge, ProvenanceEdgeInput, validate_provenance_role


ORIGIN = "source_tree"
META_SUFFIX = ".meta.yaml"
CONTENT_MARKER = ".content."
SENTINEL_SUFFIX = ".sentinel.json"

def classify_source_tree_path(path: Path) -> str:
    """Classify a path for watcher routing.

    Returns "metadata" for *.meta.yaml files, "sentinel" for sentinel files,
    "content" for files containing the content marker, else "other".
    """

    name = path.name
    if name.endswith(META_SUFFIX):
        return "metadata"
    if name.endswith(SENTINEL_SUFFIX):
        return "sentinel"
    if CONTENT_MARKER in name:
        return "content"
    return "other"


@dataclass(frozen=True)
class _PlannedNode:
    node: Node
    path: str  # workspace-relative POSIX path


@dataclass(frozen=True)
class _WorkspaceLoadResult:
    planned: Dict[str, _PlannedNode]
    path_for_id: Dict[str, str]
    sentinels: List[dict]
    tunneling: List[dict]


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _posix(path: Path) -> str:
    return path.as_posix()


def _projection_hints(path: str, anchor: str, node_id: str) -> Dict[str, str]:
    return {
        "source": ORIGIN,
        "path": path,
        "anchor": anchor,
        "slug": anchor,
        "uuid": node_id,
    }


def _normalize_node(node: Node, *, rel_path: str, anchor: str) -> Node:
    """Ensure projection hints/identity are present and consistent.

    Preserve an existing UUID so porcelain renames/moves keep identity stable;
    fall back to anchor_uuid when no UUID is present.
    """

    existing_hints = node.meta.projection_hints or {}
    node_id = existing_hints.get("uuid") or node.id or anchor_uuid(ORIGIN, rel_path, anchor)
    hints = {**existing_hints, **_projection_hints(rel_path, anchor, node_id)}
    tags = set(node.meta.tags)
    tags.add(f"projection:{ORIGIN}")
    return Node(
        type=node.type,
        id=node_id,
        name=node.name or anchor,
        semantic=node.semantic,
        body=node.body,
        meta=MetaSection(
            tags=sorted(tags),
            created=node.meta.created,
            modified=node.meta.modified,
            role=node.meta.role,
            state=node.meta.state,
            thread=node.meta.thread,
            projection_hints=hints,
            order=node.meta.order,
            lineage=node.meta.lineage,
        ),
    )


def _container_node(path: str, anchor: str) -> Node:
    node_id = anchor_uuid(ORIGIN, path, anchor)
    return Node(
        type="annotation",
        id=node_id,
        name=anchor,
        semantic=SemanticSection(inputs=[], outputs=[], edges=[]),
        body=BodySection(format="markdown", content=""),
        meta=MetaSection(
            tags=[f"projection:{ORIGIN}", "directory"],
            projection_hints=_projection_hints(path, anchor, node_id),
        ),
    )


def _anchor_for_path(path: Path) -> Tuple[str, bool]:
    """Return anchor and whether the path is a metadata file."""

    name = path.name
    if name.endswith(META_SUFFIX):
        return name[: -len(META_SUFFIX)], True
    return path.stem, False


def _format_from_extension(ext: str) -> str:
    mapping = {
        ".md": "markdown",
        ".markdown": "markdown",
        ".txt": "text",
        ".py": "python",
        ".ipynb": "notebook",
    }
    return mapping.get(ext, ext.lstrip(".") if ext else "text")


def _load_content_files(meta_path: Path, anchor: str) -> Tuple[Optional[object], Optional[str]]:
    """Load paired content files for an anchor.

    Returns (content, format) where content may be a string or mapping of filename -> content.
    """

    content_files = sorted(p for p in meta_path.parent.glob(f"{anchor}{CONTENT_MARKER}*") if p.is_file())
    if not content_files:
        return None, None

    if len(content_files) == 1:
        path = content_files[0]
        return path.read_text(encoding="utf-8"), _format_from_extension(path.suffix)

    aggregated = {p.name: p.read_text(encoding="utf-8") for p in content_files}
    # Use a stable synthetic format to keep round-trips deterministic when multiple content files exist.
    return aggregated, "multi_content"


def _sentinel_path(meta_path: Path, anchor: str) -> Path:
    return meta_path.with_name(f"{anchor}{SENTINEL_SUFFIX}")


def _load_sentinel(meta_path: Path, anchor: str) -> Optional[dict]:
    path = _sentinel_path(meta_path, anchor)
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"reason": "sentinel payload is not valid JSON"}


def _load_node_files(
    file_path: Path,
    workspace: Path,
) -> Tuple[_PlannedNode, str, Optional[dict], bool]:
    """Load a node from either metadata+content pairing or legacy single-file."""

    anchor, is_meta = _anchor_for_path(file_path)
    rel_path = _posix(file_path.relative_to(workspace))

    sentinel = _load_sentinel(file_path, anchor) if is_meta else None

    tunneling = False

    if is_meta:
        loaded = load_node(file_path)
        content = None
        inferred_format = None
        if sentinel is None:
            content, inferred_format = _load_content_files(file_path, anchor)
        if sentinel is None and content is None and loaded.type != "annotation" and loaded.body.content:
            tunneling = True
        body_format = loaded.body.format or inferred_format or "markdown"
        body_content = content if content is not None else loaded.body.content
        normalized = _normalize_node(
            Node(
                type=loaded.type,
                id=loaded.id,
                name=loaded.name,
                semantic=loaded.semantic,
                body=BodySection(format=body_format, content=body_content),
                meta=loaded.meta,
            ),
            rel_path=rel_path,
            anchor=anchor,
        )
    else:
        loaded = load_node(file_path)
        normalized = _normalize_node(loaded, rel_path=rel_path, anchor=anchor)

    planned_node = _PlannedNode(node=normalized, path=rel_path)
    return planned_node, rel_path, sentinel, tunneling


def _load_workspace(nodes_dir: Path) -> _WorkspaceLoadResult:
    """Load all node files and synthetic containers keyed by node id."""

    workspace = nodes_dir.parent
    planned: Dict[str, _PlannedNode] = {}
    path_for_id: Dict[str, str] = {}
    sentinels: List[dict] = []
    tunneling: List[dict] = []

    meta_files = sorted(nodes_dir.rglob(f"*{META_SUFFIX}"))
    legacy_files = sorted(
        path for path in nodes_dir.rglob("*.yaml") if path.is_file() and not path.name.endswith(META_SUFFIX)
    )
    if legacy_files:
        example = _posix(legacy_files[0].relative_to(workspace))
        raise ValueError(
            "legacy single-file YAML nodes are unsupported; "
            f"found {len(legacy_files)} file(s) (example: {example})"
        )
    file_iterable = meta_files

    # Gather real node files.
    for file_path in file_iterable:
        planned_node, rel_path, sentinel, tunneled = _load_node_files(file_path, workspace)
        planned[planned_node.node.id] = planned_node
        path_for_id[planned_node.node.id] = rel_path
        if sentinel is not None:
            sentinels.append(
                {
                    "path": rel_path,
                    "anchor": planned_node.node.name or "",
                    "node_id": planned_node.node.id,
                    "node_type": planned_node.node.type,
                    "sentinel": sentinel,
                }
            )
        if tunneled:
            tunneling.append(
                {
                    "path": rel_path,
                    "anchor": planned_node.node.name or "",
                    "node_id": planned_node.node.id,
                    "node_type": planned_node.node.type,
                }
            )

    # Containers: every directory in the tree plus root "."
    directories = set()
    for rel in path_for_id.values():
        parent = Path(rel).parent
        while True:
            directories.add(parent)
            if parent == Path("."):
                break
            parent = parent.parent
    if not directories:
        directories.add(Path("."))

    for directory in sorted(directories):
        path_str = _posix(directory)
        anchor = "root" if path_str == "." else directory.name
        container = _container_node(path_str, anchor)
        planned.setdefault(container.id, _PlannedNode(node=container, path=path_str))
        path_for_id.setdefault(container.id, path_str)

    return _WorkspaceLoadResult(
        planned=planned,
        path_for_id=path_for_id,
        sentinels=sentinels,
        tunneling=tunneling,
    )


def _find_orphan_content(nodes_dir: Path) -> List[str]:
    workspace = nodes_dir.parent
    orphan_paths: List[str] = []
    for path in sorted(nodes_dir.rglob(f"*{CONTENT_MARKER}*")):
        if not path.is_file():
            continue
        name = path.name
        if CONTENT_MARKER not in name:
            continue
        anchor = name.split(CONTENT_MARKER, 1)[0]
        meta_path = path.with_name(f"{anchor}{META_SUFFIX}")
        if not meta_path.exists():
            orphan_paths.append(_posix(path.relative_to(workspace)))
    return orphan_paths


def _orphan_diagnostic_payload(path: str, workspace: Path) -> Dict[str, object]:
    return {
        "projection_origin": ORIGIN,
        "finding": {
            "rule_id": "SOURCE_TREE_ORPHAN_CONTENT",
            "message": f"orphan content file without matching metadata: {path}",
            "severity": "warning",
            "path": path,
        },
        "location": {"workspace": _posix(workspace), "container": _posix(Path(path).parent)},
    }


def _sentinel_diagnostic_payload(entry: dict, workspace: Path) -> Dict[str, object]:
    sentinel = entry.get("sentinel") or {}
    reason = sentinel.get("reason") or "node payload marked non-representable"
    return {
        "projection_origin": ORIGIN,
        "finding": {
            "rule_id": "SOURCE_TREE_NONREPRESENTABLE",
            "message": reason,
            "severity": "warning",
            "node_id": entry.get("node_id"),
            "node_type": entry.get("node_type"),
            "path": entry.get("path"),
        },
        "location": {"workspace": _posix(workspace), "container": _posix(Path(entry.get("path", ".")).parent)},
    }


def _tunneling_diagnostic_payload(entry: dict, workspace: Path) -> Dict[str, object]:
    return {
        "projection_origin": ORIGIN,
        "finding": {
            "rule_id": "SOURCE_TREE_TUNNELING_METADATA",
            "message": "non-annotation payload must be in content files",
            "severity": "error",
            "node_id": entry.get("node_id"),
            "node_type": entry.get("node_type"),
            "path": entry.get("path"),
        },
        "location": {"workspace": _posix(workspace), "container": _posix(Path(entry.get("path", ".")).parent)},
    }


def _sorted_node_ids(planned: Dict[str, _PlannedNode]) -> List[str]:
    return [node_id for node_id, _ in sorted(planned.items(), key=lambda item: item[1].path)]


def _order_key(node: Node, path: str) -> Tuple[int, int, str, str]:
    order = node.meta.order or {}
    position = order.get("position")
    key = order.get("key") or ""
    prefix = 0 if position is not None else 1
    return (prefix, position if position is not None else 0, key, path)


def _derive_structural_edges(planned: Dict[str, _PlannedNode], path_for_id: Dict[str, str]) -> Dict[str, GraphEdge]:
    edges: Dict[str, GraphEdge] = {}
    children: Dict[str, List[str]] = defaultdict(list)
    id_for_path = {v: k for k, v in path_for_id.items()}
    reference_role = validate_provenance_role("references")

    for node_id, planned_node in planned.items():
        path = Path(planned_node.path)
        if path == Path("."):
            continue
        parent = path.parent
        parent_path = _posix(parent) if parent != Path("") else "."
        parent_id = id_for_path.get(parent_path)
        if parent_id:
            children[parent_path].append(planned_node.path)
            edge_id = anchor_uuid(ORIGIN, f"{parent_path}->{planned_node.path}", "section")
            edges[edge_id] = GraphEdge(
                id=edge_id,
                type="annotation",
                from_id=parent_id,
                to_id=node_id,
                role="section",
                projection=_projection_hints(
                    planned_node.path,
                    (planned_node.node.meta.projection_hints or {}).get("anchor", Path(planned_node.path).stem),
                    node_id,
                ),
            )
            prov_edge_id = anchor_uuid(ORIGIN, f"{planned_node.path}->{parent_path}", "references")
            edges[prov_edge_id] = GraphEdge(
                id=prov_edge_id,
                type="annotation",
                from_id=node_id,
                to_id=parent_id,
                role=reference_role,
                projection=_projection_hints(
                    planned_node.path,
                    (planned_node.node.meta.projection_hints or {}).get("anchor", Path(planned_node.path).stem),
                    node_id,
                ),
                meta={"tags": ["provenance:source_tree"], "path": planned_node.path},
            )

    # Next edges within each sibling set.
    for _parent_path, child_paths in children.items():
        sorted_children = sorted(child_paths, key=lambda p: _order_key(planned[id_for_path[p]].node, p))
        for idx in range(len(sorted_children) - 1):
            current_path = sorted_children[idx]
            next_path = sorted_children[idx + 1]
            current_id = id_for_path[current_path]
            next_id = id_for_path[next_path]
            edge_id = anchor_uuid(ORIGIN, f"{current_path}->{next_path}", "next")
            edges[edge_id] = GraphEdge(
                id=edge_id,
                type="annotation",
                from_id=current_id,
                to_id=next_id,
                role="next",
                projection=_projection_hints(
                    current_path,
                    (planned[id_for_path[current_path]].node.meta.projection_hints or {}).get(
                        "anchor", Path(current_path).stem
                    ),
                    current_id,
                ),
            )

    return edges


def _node_to_mapping(node: Node) -> Dict[str, object]:
    return {
        "type": node.type,
        "id": node.id,
        **({"name": node.name} if node.name is not None else {}),
        "semantic": {
            "inputs": [
                {
                    "name": port.name,
                    **({"type": port.type} if port.type is not None else {}),
                    **({"description": port.description} if port.description is not None else {}),
                }
                for port in node.semantic.inputs
            ],
            "outputs": [
                {
                    "name": port.name,
                    **({"type": port.type} if port.type is not None else {}),
                    **({"description": port.description} if port.description is not None else {}),
                }
                for port in node.semantic.outputs
            ],
            "edges": [
                {"kind": edge.kind, "to": edge.to, **({"role": edge.role} if edge.role is not None else {})}
                for edge in node.semantic.edges
            ],
        },
        "body": {"format": node.body.format, "content": node.body.content},
        "meta": {
            "tags": list(node.meta.tags),
            **({"created": node.meta.created} if node.meta.created is not None else {}),
            **({"modified": node.meta.modified} if node.meta.modified is not None else {}),
            **({"role": node.meta.role} if node.meta.role is not None else {}),
            **({"state": node.meta.state} if node.meta.state is not None else {}),
            **({"thread": node.meta.thread} if node.meta.thread is not None else {}),
            **({"order": node.meta.order} if node.meta.order is not None else {}),
            **({"projection_hints": node.meta.projection_hints} if node.meta.projection_hints else {}),
            **({"lineage": node.meta.lineage} if node.meta.lineage is not None else {}),
        },
    }


def _edge_to_mapping(edge: GraphEdge, *, use_provenance: bool = False) -> Dict[str, object]:
    if use_provenance and is_provenance_edge(edge):
        return build_provenance_edge_mapping(
            ProvenanceEdgeInput(
                edge_id=edge.id,
                from_id=edge.from_id,
                to_id=edge.to_id,
                role=edge.role,
                projection=edge.projection,
                meta=edge.meta,
            )
        )

    return {
        "id": edge.id,
        "type": edge.type,
        "from": edge.from_id,
        "to": edge.to_id,
        **({"role": edge.role} if edge.role is not None else {}),
        **({"projection": edge.projection} if edge.projection is not None else {}),
        **({"meta": edge.meta} if edge.meta is not None else {}),
    }


def _event(event_type: str, payload: Dict[str, object], ts: str, actor: Optional[str], context: Optional[str]) -> EventDict:
    return {
        "id": random_uuid(),
        "ts": ts,
        "type": event_type,
        "actor": actor,
        "context": context,
        "prev": None,
        "hash": "",
        "payload": payload,
    }


def _is_source_tree_node(node: Node) -> bool:
    hints = node.meta.projection_hints or {}
    if hints.get("source") == ORIGIN:
        return True
    return f"projection:{ORIGIN}" in node.meta.tags


def _is_source_tree_edge(edge: GraphEdge) -> bool:
    if edge.role not in {"section", "next"}:
        return False
    projection = edge.projection or {}
    return projection.get("source") == ORIGIN


def plan_source_tree_changes(
    nodes_dir: Path,
    canonical: BackboneGraph,
    *,
    timestamp: Optional[str] = None,
    actor: Optional[str] = None,
    context: Optional[str] = None,
) -> List[EventDict]:
    """Plan deterministic events to reconcile nodes_dir with canonical graph."""

    workspace_result = _load_workspace(nodes_dir)
    planned_nodes = workspace_result.planned
    path_for_id = workspace_result.path_for_id
    sentinels = workspace_result.sentinels
    tunneling = workspace_result.tunneling
    desired_edges = _derive_structural_edges(planned_nodes, path_for_id)
    ts = timestamp or _now_iso()
    workspace = nodes_dir.parent

    events: List[EventDict] = []

    for orphan_path in _find_orphan_content(nodes_dir):
        payload = _orphan_diagnostic_payload(orphan_path, workspace)
        events.append(_event("diagnostic_created", payload, ts, actor, context))

    for entry in sentinels:
        payload = _sentinel_diagnostic_payload(entry, workspace)
        events.append(_event("diagnostic_created", payload, ts, actor, context))

    tunneling_ids = {entry.get("node_id") for entry in tunneling}
    if tunneling:
        for entry in tunneling:
            payload = _tunneling_diagnostic_payload(entry, workspace)
            events.append(_event("diagnostic_created", payload, ts, actor, context))

        for entry in tunneling:
            node_id = entry.get("node_id")
            if node_id in canonical.nodes:
                continue
            planned_nodes.pop(node_id, None)
            path_for_id.pop(node_id, None)
        desired_edges = _derive_structural_edges(planned_nodes, path_for_id)

    # Creates/updates
    for node_id in _sorted_node_ids(planned_nodes):
        node = planned_nodes[node_id].node
        payload = {"node": _node_to_mapping(node)}
        if node_id in canonical.nodes:
            if node_id in tunneling_ids:
                continue
            current = _node_to_mapping(canonical.nodes[node_id])
            if current == payload["node"]:
                continue
            payload["prior_id"] = node_id
            etype = "node_updated"
        else:
            etype = "node_created"
        events.append(_event(etype, payload, ts, actor, context))

    for edge_id, edge in sorted(desired_edges.items()):
        if edge_id in canonical.edges:
            existing = canonical.edges[edge_id]
            if (
                existing.type == edge.type
                and existing.from_id == edge.from_id
                and existing.to_id == edge.to_id
                and existing.role == edge.role
                and (existing.projection or {}) == (edge.projection or {})
            ):
                continue
        events.append(_event("edge_created", {"edge": _edge_to_mapping(edge, use_provenance=True)}, ts, actor, context))

    # Deletions
    delete_nodes = sorted(node_id for node_id in canonical.nodes if node_id not in planned_nodes)
    for node_id in delete_nodes:
        events.append(_event("node_deleted", {"id": node_id}, ts, actor, context))

    delete_edges = sorted(
        edge_id for edge_id, edge in canonical.edges.items() if _is_source_tree_edge(edge) and edge_id not in desired_edges
    )
    for edge_id in delete_edges:
        events.append(_event("edge_deleted", {"id": edge_id}, ts, actor, context))

    return events
