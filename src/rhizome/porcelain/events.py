"""Porcelain helpers to build chunk events for edits/split/join/relabel."""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple
from uuid import uuid4

from rhizome.tools.chunker import Chunk, ChunkReason


def _make_reason(reason_kind: str, source: str, rule_id: Optional[str], start: int, end: int, label: Optional[str] = None) -> ChunkReason:
    return ChunkReason(
        reason_kind=reason_kind,
        source=source,
        rule_id=rule_id,
        label=label,
        start=start,
        end=end,
    )


def chunk_edit_event(
    *,
    doc_identity: str,
    projection_origin: str,
    chunk_id: str,
    start: int,
    end: int,
    text: str,
    semantic_role: Dict[str, object],
    reasons: List[Dict[str, object]],
    actor: str,
    tool: str,
    version: str,
    rule_id: Optional[str] = None,
) -> Dict[str, object]:
    """Build a chunk_created event for an edit (replace text for existing id)."""

    chunk = Chunk(
        chunk_id=chunk_id,
        start=start,
        end=end,
        text=text,
        semantic_role=semantic_role,
        reasons=[
            _make_reason(
                r["reason_kind"],
                r["source"],
                r.get("rule_id"),
                r.get("start", start),
                r.get("end", end),
                r.get("label"),
            )
            for r in reasons
        ],
    )
    return _chunk_event_payload(doc_identity, projection_origin, chunk, actor, tool, version)


def chunk_split_event(
    *,
    doc_identity: str,
    projection_origin: str,
    parent_chunk: Chunk,
    new_spans: Sequence[Tuple[int, int]],
    semantic_role: Optional[Dict[str, object]] = None,
    reason_kind: str = "split",
    lineage_parent: Optional[str] = None,
    actor: str,
    tool: str,
    version: str,
) -> List[Dict[str, object]]:
    """Split a parent chunk into new chunks with lineage preserved."""

    events: List[Dict[str, object]] = []
    for start, end in new_spans:
        child_chunk = Chunk(
            chunk_id=str(uuid4()),
            start=start,
            end=end,
            text=parent_chunk.text[start - parent_chunk.start : end - parent_chunk.start],
            semantic_role=semantic_role or parent_chunk.semantic_role,
            reasons=[
                _make_reason(
                    reason_kind,
                    "porcelain",
                    None,
                    start,
                    end,
                    label=lineage_parent or str(parent_chunk.chunk_id),
                )
            ],
        )
        events.append(_chunk_event_payload(doc_identity, projection_origin, child_chunk, actor, tool, version))
    return events


def chunk_relabel_event(
    *,
    doc_identity: str,
    projection_origin: str,
    chunk: Chunk,
    new_role: Dict[str, object],
    actor: str,
    tool: str,
    version: str,
) -> Dict[str, object]:
    """Relabel a chunk by emitting a replacement with updated semantic_role."""

    relabeled = Chunk(
        chunk_id=chunk.chunk_id,
        start=chunk.start,
        end=chunk.end,
        text=chunk.text,
        semantic_role=new_role,
        reasons=[
            _make_reason("relabel", "porcelain", None, chunk.start, chunk.end, label=str(chunk.chunk_id)),
        ],
    )
    return _chunk_event_payload(doc_identity, projection_origin, relabeled, actor, tool, version)


def chunk_join_event(
    *,
    doc_identity: str,
    projection_origin: str,
    chunks: Sequence[Chunk],
    new_text: str,
    new_role: Optional[Dict[str, object]],
    actor: str,
    tool: str,
    version: str,
) -> Dict[str, object]:
    """Join multiple chunks into a single replacement chunk with lineage."""

    if not chunks:
        raise ValueError("chunks must be non-empty for join")
    start = min(c.start for c in chunks)
    end = max(c.end for c in chunks)
    joined = Chunk(
        chunk_id=str(uuid4()),
        start=start,
        end=end,
        text=new_text,
        semantic_role=new_role or (chunks[0].semantic_role if chunks else None),
        reasons=[
            _make_reason(
                "join",
                "porcelain",
                None,
                start,
                end,
                label=",".join(str(c.chunk_id) for c in chunks),
            )
        ],
    )
    return _chunk_event_payload(doc_identity, projection_origin, joined, actor, tool, version)


def _chunk_event_payload(
    doc_identity: str, projection_origin: str, chunk: Chunk, actor: str, tool: str, version: str
) -> Dict[str, object]:
    return {
        "id": f"evt-{uuid4()}",
        "ts": "2025-01-01T00:00:00Z",
        "type": "chunk_replaced" if chunk.chunk_id else "chunk_created",
        "actor": actor,
        "metadata": {"tool": tool, "version": version},
        "payload": {
            "doc_identity": doc_identity,
            "projection_origin": projection_origin,
            "chunk": {
                "chunk_id": chunk.chunk_id,
                "start": chunk.start,
                "end": chunk.end,
                "text": chunk.text,
                "semantic_role": chunk.semantic_role,
                "reasons": [
                    {
                        "reason_kind": reason.reason_kind,
                        "source": reason.source,
                        "rule_id": reason.rule_id,
                        "label": reason.label,
                        "range": {"start": reason.start, "end": reason.end},
                    }
                    for reason in chunk.reasons
                ],
            },
        },
    }
