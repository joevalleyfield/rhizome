"""Helpers for creating annotation events via CLI surfaces."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, Optional, Sequence

from rhizome.ids import random_uuid
from rhizome.nodes import ALLOWED_NODE_TYPES, BodySection, MetaSection, Node, SemanticEdge, SemanticSection, dump_node
from rhizome.projection.metadata import validate_projection_hints
from rhizome.tools.recompute import apply_batch

TOOL_NAME = "annotation_cli"
TOOL_VERSION = "0.1.0"


class AnnotationAttachmentError(ValueError):
    """Raised when annotation attachment input is invalid."""


@dataclass
class AnnotationInput:
    """User-supplied inputs needed to construct an annotation node."""

    target_id: str
    target_type: str
    body_format: str
    body_content: str
    name: Optional[str] = None
    attachment_role: Optional[str] = None
    attachment_path: Optional[str] = None
    annotation_role: Optional[str] = None
    state: Optional[str] = None
    thread: Optional[str] = None
    tags: Optional[Sequence[str]] = None
    projection_hints: Optional[Dict[str, Optional[str]]] = None
    order: Optional[Dict[str, object]] = None
    annotation_id: Optional[str] = None
    created_ts: Optional[str] = None


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _sanitize_name(name: str) -> str:
    return name.strip().replace(" ", "-")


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
                    **({"role": edge.role} if edge.role is not None else {}),
                    **({"path": edge.path} if edge.path is not None else {}),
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
            **({"created": node.meta.created} if node.meta.created is not None else {}),
            **({"modified": node.meta.modified} if node.meta.modified is not None else {}),
            **({"role": node.meta.role} if node.meta.role is not None else {}),
            **({"state": node.meta.state} if node.meta.state is not None else {}),
            **({"thread": node.meta.thread} if node.meta.thread is not None else {}),
            **({"projection_hints": node.meta.projection_hints} if node.meta.projection_hints else {}),
            **({"order": node.meta.order} if node.meta.order is not None else {}),
            **({"lineage": node.meta.lineage} if node.meta.lineage is not None else {}),
        },
    }
    if data["name"] is None:
        del data["name"]
    return data


def _dedupe_tags(user_tags: Optional[Sequence[str]]) -> list[str]:
    tags = ["annotation"]
    for tag in user_tags or []:
        if tag and tag not in tags:
            tags.append(tag)
    return tags


def build_annotation_node(params: AnnotationInput) -> Node:
    """Construct an annotation node from user input."""

    if params.target_type not in ALLOWED_NODE_TYPES:
        raise AnnotationAttachmentError(
            f"unsupported annotation target type: {params.target_type}; expected one of {sorted(ALLOWED_NODE_TYPES)}"
        )
    if not params.body_format or not params.body_format.strip():
        raise AnnotationAttachmentError("annotation body format is required")
    if params.body_content is None or not str(params.body_content).strip():
        raise AnnotationAttachmentError("annotation body content cannot be empty")

    annotation_id = params.annotation_id or random_uuid()
    created_ts = params.created_ts or _now_iso()
    cleaned_name = params.name.strip() if params.name else None
    cleaned_attachment_role = params.attachment_role.strip() if params.attachment_role else None
    cleaned_annotation_role = params.annotation_role.strip() if params.annotation_role else None
    cleaned_state = params.state.strip() if params.state else None
    cleaned_thread = params.thread.strip() if params.thread else None
    cleaned_path = params.attachment_path.strip() if params.attachment_path else None

    projection_hints = None
    if params.projection_hints:
        candidate = {k: v for k, v in params.projection_hints.items() if v is not None and str(v).strip()}
        validation = validate_projection_hints(candidate)
        if validation.errors:
            details = "; ".join(f"{err.path}: {err.message}" for err in validation.errors)
            raise AnnotationAttachmentError(f"invalid projection hints: {details}")
        projection_hints = validation.value
    order = params.order if params.order else None

    meta = MetaSection(
        tags=_dedupe_tags(params.tags),
        created=created_ts,
        role=cleaned_annotation_role,
        state=cleaned_state,
        thread=cleaned_thread,
        projection_hints=projection_hints,
        order=order,
    )
    semantic = SemanticSection(
        inputs=[],
        outputs=[],
        edges=[
            SemanticEdge(kind="annotation", to=params.target_id, role=cleaned_attachment_role, path=cleaned_path)
        ],
    )
    body = BodySection(format=params.body_format.strip(), content=params.body_content)

    return Node(
        type="annotation",
        id=annotation_id,
        name=cleaned_name,
        semantic=semantic,
        body=body,
        meta=meta,
    )


def persist_annotation(nodes_dir: Path, annotation: Node) -> Path:
    """Write an annotation node to the workspace, refusing to overwrite existing files."""

    nodes_dir.mkdir(parents=True, exist_ok=True)
    filename = _sanitize_name(annotation.name) if annotation.name else annotation.id
    path = nodes_dir / f"{filename}.yaml"
    if path.exists():
        raise AnnotationAttachmentError(f"annotation file already exists: {path}")
    dump_node(annotation, path)
    return path


def append_annotation_event(
    log_path: Path, annotation: Node, *, actor: str | None = None, context: str | None = None, ts: str | None = None
) -> Iterable[dict]:
    """Append an annotation_created event to the log."""

    event = {
        "id": random_uuid(),
        "ts": ts or _now_iso(),
        "type": "annotation_created",
        "actor": actor or TOOL_NAME,
        "context": context,
        "payload": {"annotation": _node_to_mapping(annotation)},
    }
    metadata = event.get("metadata") or {}
    if metadata and not isinstance(metadata, dict):  # pragma: no cover - guardrail
        raise AnnotationAttachmentError("annotation metadata must be an object")
    if not isinstance(metadata, dict):
        metadata = {}
    metadata.setdefault("tool", TOOL_NAME)
    metadata.setdefault("version", TOOL_VERSION)
    event["metadata"] = metadata

    result = apply_batch(log_path, [event], preview=False, allowed_actors=[event["actor"]], allowed_tools=[TOOL_NAME])
    if result.get("status") != "ok":
        raise AnnotationAttachmentError(f"failed to append annotation: {result}")
    return [event]
