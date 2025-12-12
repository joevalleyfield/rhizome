"""TUI-facing bridge to porcelain emit/recompute helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional

from rhizome.porcelain import api
from rhizome.tools.chunker import Chunk


def submit_edit(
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
    allowed_actors: Optional[list[str]] = None,
    allowed_tools: Optional[list[str]] = None,
) -> Dict[str, object]:
    """Submit an edit through porcelain API and return recompute result."""

    return api.emit_edit(
        log_path=log_path,
        doc_identity=doc_identity,
        projection_origin=projection_origin,
        chunk_id=chunk_id,
        start=start,
        end=end,
        text=text,
        semantic_role=semantic_role,
        actor=actor,
        tool=tool,
        version=version,
        preview=preview,
        quarantine=quarantine,
        allowed_actors=allowed_actors,
        allowed_tools=allowed_tools,
    )


def submit_relabel(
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
    allowed_actors: Optional[list[str]] = None,
    allowed_tools: Optional[list[str]] = None,
) -> Dict[str, object]:
    """Submit a relabel through porcelain API and return recompute result."""

    return api.emit_relabel(
        log_path=log_path,
        doc_identity=doc_identity,
        projection_origin=projection_origin,
        chunk=chunk,
        new_role=new_role,
        actor=actor,
        tool=tool,
        version=version,
        preview=preview,
        quarantine=quarantine,
        allowed_actors=allowed_actors,
        allowed_tools=allowed_tools,
    )
