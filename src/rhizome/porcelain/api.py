"""Thin porcelain-facing API for emitting chunk events and reloading."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

from rhizome.porcelain import events, reload
from rhizome.tools.chunker import Chunk


def emit_edit(
    *,
    log_path: Path,
    doc_identity: str,
    projection_origin: str,
    chunk_id: str,
    start: int,
    end: int,
    text: str,
    semantic_role: Dict[str, object],
    actor: str,
    tool: str,
    version: str,
    preview: bool = False,
    quarantine: Optional[Path] = None,
    allowed_actors: Optional[List[str]] = None,
    allowed_tools: Optional[List[str]] = None,
) -> Dict[str, object]:
    """Emit a chunk edit event and trigger recompute."""

    event = events.chunk_edit_event(
        doc_identity=doc_identity,
        projection_origin=projection_origin,
        chunk_id=chunk_id,
        start=start,
        end=end,
        text=text,
        semantic_role=semantic_role,
        reasons=[
            {
                "reason_kind": "manual",
                "source": "porcelain",
                "rule_id": "edit",
                "start": start,
                "end": end,
            }
        ],
        actor=actor,
        tool=tool,
        version=version,
    )
    return reload.emit_and_recompute(
        log_path,
        [event],
        preview=preview,
        quarantine=quarantine,
        allowed_actors=allowed_actors,
        allowed_tools=allowed_tools,
    )


def emit_relabel(
    *,
    log_path: Path,
    doc_identity: str,
    projection_origin: str,
    chunk: Chunk,
    new_role: Dict[str, object],
    actor: str,
    tool: str,
    version: str,
    preview: bool = False,
    quarantine: Optional[Path] = None,
    allowed_actors: Optional[List[str]] = None,
    allowed_tools: Optional[List[str]] = None,
) -> Dict[str, object]:
    """Emit a relabel event for an existing chunk and trigger recompute."""

    event = events.chunk_relabel_event(
        doc_identity=doc_identity,
        projection_origin=projection_origin,
        chunk=chunk,
        new_role=new_role,
        actor=actor,
        tool=tool,
        version=version,
    )
    return reload.emit_and_recompute(
        log_path,
        [event],
        preview=preview,
        quarantine=quarantine,
        allowed_actors=allowed_actors,
        allowed_tools=allowed_tools,
    )
