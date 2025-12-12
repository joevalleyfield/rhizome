"""Deterministic chunking pipeline (LSP-first placeholder with heuristic fallback)."""

from __future__ import annotations

import argparse
import hashlib
import json
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple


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


def segment_text(
    content: str,
    *,
    doc_identity: str,
    projection_origin: str = "markdown",
) -> List[Chunk]:
    """Produce deterministic chunks from content (LSP placeholder + heuristic fallback)."""
    normalized = _normalize_text(content)
    spans = _split_by_blank_lines(normalized)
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
) -> List[Chunk]:
    content = path.read_text(encoding="utf-8")
    identity = doc_identity or str(path)
    return segment_text(content, doc_identity=identity, projection_origin=projection_origin)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Deterministic chunker (LSP-first placeholder with heuristic fallback).")
    parser.add_argument("files", nargs="+", type=Path, help="Files to chunk.")
    parser.add_argument("--projection-origin", default="markdown", help="Projection origin label for chunk ids.")
    parser.add_argument("--doc-identity", help="Override document identity used to derive chunk ids.")
    parser.add_argument("--format", choices=["json", "text"], default="text", help="Output format.")
    args = parser.parse_args(argv)

    all_chunks: List[dict] = []
    for file_path in sorted(args.files, key=lambda p: str(p)):
        chunks = chunk_file(file_path, projection_origin=args.projection_origin, doc_identity=args.doc_identity or str(file_path))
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
