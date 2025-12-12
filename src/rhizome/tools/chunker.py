"""Deterministic chunking pipeline (LSP-first placeholder with heuristic fallback)."""

from __future__ import annotations

import argparse
import hashlib
import json
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple, Optional


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    start: int
    end: int
    text: str

    def to_dict(self) -> dict:
        return {"chunk_id": self.chunk_id, "start": self.start, "end": self.end, "text": self.text}


def _normalize_text(text: str) -> str:
    """Normalize input so segmentation stays deterministic across platforms."""
    # Normalize line endings; preserve trailing newline to keep offsets stable.
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return text


def _derive_chunk_id(doc_identity: str, projection_origin: str, start: int, end: int, text: str) -> str:
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    payload = f"{doc_identity}|{projection_origin}|{start}:{end}|{digest}"
    return str(uuid.uuid5(uuid.NAMESPACE_URL, payload))


def _split_by_blank_lines(content: str) -> List[Tuple[int, int]]:
    """Very simple fallback segmentation: split on double newlines."""
    spans: List[Tuple[int, int]] = []
    cursor = 0
    while cursor < len(content):
        next_break = content.find("\n\n", cursor)
        if next_break == -1:
            spans.append((cursor, len(content)))
            break
        end = next_break + 2  # include both newlines to preserve reassembly
        spans.append((cursor, end))
        cursor = end
    if not spans:
        spans.append((0, len(content)))
    return spans


def _split_by_lines(content: str, max_lines: int = 80) -> List[Tuple[int, int]]:
    """Line-limited fallback to keep chunk sizes bounded."""
    spans: List[Tuple[int, int]] = []
    start = 0
    line_count = 0
    for idx, ch in enumerate(content):
        if ch == "\n":
            line_count += 1
        if line_count >= max_lines:
            end = idx + 1
            spans.append((start, end))
            start = end
            line_count = 0
    if start < len(content):
        spans.append((start, len(content)))
    if not spans:
        spans.append((0, len(content)))
    return spans


def _pick_spans(
    content: str,
    *,
    preferred_spans: Optional[List[Tuple[int, int]]] = None,
    max_lines: int = 80,
    prefer_blank_lines: bool = True,
) -> List[Tuple[int, int]]:
    """Prefer provided spans (LSP/folding) else fallback to structured heuristics."""
    if preferred_spans:
        ordered = sorted(preferred_spans, key=lambda span: (span[0], span[1]))
        return ordered

    if prefer_blank_lines:
        spans = _split_by_blank_lines(content)
        if spans:
            return spans
    spans = _split_by_lines(content, max_lines=max_lines)
    if spans:
        return spans
    return [(0, len(content))]


def segment_text(
    content: str,
    *,
    doc_identity: str,
    projection_origin: str = "markdown",
    max_lines: int = 80,
    prefer_blank_lines: bool = True,
    preferred_spans: Optional[List[Tuple[int, int]]] = None,
) -> List[Chunk]:
    """Produce deterministic chunks from content (LSP placeholder + heuristic fallback)."""
    normalized = _normalize_text(content)
    spans = _pick_spans(
        normalized,
        preferred_spans=preferred_spans,
        max_lines=max_lines,
        prefer_blank_lines=prefer_blank_lines,
    )
    chunks: List[Chunk] = []
    for start, end in spans:
        text = normalized[start:end]
        chunk_id = _derive_chunk_id(doc_identity, projection_origin, start, end, text)
        chunks.append(Chunk(chunk_id=chunk_id, start=start, end=end, text=text))
    return chunks


def chunk_file(
    path: Path,
    *,
    projection_origin: str = "markdown",
    doc_identity: str | None = None,
    max_lines: int = 80,
    prefer_blank_lines: bool = True,
    preferred_spans: Optional[List[Tuple[int, int]]] = None,
) -> List[Chunk]:
    content = path.read_text(encoding="utf-8")
    identity = doc_identity or str(path)
    return segment_text(
        content,
        doc_identity=identity,
        projection_origin=projection_origin,
        max_lines=max_lines,
        prefer_blank_lines=prefer_blank_lines,
        preferred_spans=preferred_spans,
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Deterministic chunker (LSP-first placeholder with heuristic fallback).")
    parser.add_argument("files", nargs="+", type=Path, help="Files to chunk.")
    parser.add_argument("--projection-origin", default="markdown", help="Projection origin label for chunk ids.")
    parser.add_argument("--doc-identity", help="Override document identity used to derive chunk ids.")
    parser.add_argument("--format", choices=["json", "text"], default="text", help="Output format.")
    parser.add_argument(
        "--max-lines",
        type=int,
        default=80,
        help="Maximum lines per chunk for structured fallback while LSP integration is pending.",
    )
    parser.add_argument(
        "--spans",
        type=Path,
        help="Optional JSON file of preferred spans [{'start': int, 'end': int}] from LSP/folding.",
    )
    args = parser.parse_args(argv)

    preferred_spans: Optional[List[Tuple[int, int]]] = None
    if args.spans:
        span_data = json.loads(args.spans.read_text(encoding="utf-8"))
        preferred_spans = []
        for entry in span_data:
            if not isinstance(entry, dict):
                continue
            start = entry.get("start")
            end = entry.get("end")
            if isinstance(start, int) and isinstance(end, int):
                preferred_spans.append((start, end))

    all_chunks: List[dict] = []
    for file_path in sorted(args.files, key=lambda p: str(p)):
        chunks = chunk_file(
            file_path,
            projection_origin=args.projection_origin,
            doc_identity=args.doc_identity or str(file_path),
            preferred_spans=preferred_spans,
        )
        if args.format == "text":
            print(f"# {file_path}")
            for chunk in chunks:
                print(f"{chunk.chunk_id} {chunk.start}:{chunk.end}")
        else:
            all_chunks.append({"file": str(file_path), "chunks": [chunk.to_dict() for chunk in chunks]})
    if args.format == "json":
        print(json.dumps(all_chunks, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
