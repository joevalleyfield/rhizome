"""Deterministic chunking pipeline (LSP-first placeholder with heuristic fallback)."""

from __future__ import annotations

import argparse
import hashlib
import json
import shlex
import sys
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple, Optional, Dict


@dataclass(frozen=True)
class ChunkReason:
    reason_kind: str
    source: str
    rule_id: Optional[str]
    label: Optional[str]
    start: int
    end: int
    message: Optional[str] = None
    provenance: Optional[Dict[str, object]] = None
    confidence: Optional[float] = None

    def to_dict(self) -> dict:
        data = {
            "reason_kind": self.reason_kind,
            "source": self.source,
            "rule_id": self.rule_id,
            "label": self.label,
            "range": {"start": self.start, "end": self.end},
        }
        if self.message is not None:
            data["message"] = self.message
        if self.provenance is not None:
            data["provenance"] = self.provenance
        if self.confidence is not None:
            data["confidence"] = self.confidence
        return data


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    start: int
    end: int
    text: str
    semantic_role: Optional[Dict[str, object]]
    reasons: List[ChunkReason]

    def to_dict(self) -> dict:
        return {
            "chunk_id": self.chunk_id,
            "start": self.start,
            "end": self.end,
            "text": self.text,
            "semantic_role": self.semantic_role,
            "reasons": [reason.to_dict() for reason in self.reasons],
        }


def _normalize_text(text: str) -> str:
    """Normalize input so segmentation stays deterministic across platforms."""
    # Normalize line endings; preserve trailing newline to keep offsets stable.
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return text


def _derive_chunk_id(doc_identity: str, projection_origin: str, start: int, end: int, text: str) -> str:
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    payload = f"{doc_identity}|{projection_origin}|{start}:{end}|{digest}"
    return str(uuid.uuid5(uuid.NAMESPACE_URL, payload))


def _infer_language_id(path: Path, override: Optional[str]) -> str:
    if override:
        return override
    mapping = {
        ".py": "python",
        ".md": "markdown",
        ".markdown": "markdown",
        ".json": "json",
        ".yml": "yaml",
        ".yaml": "yaml",
        ".txt": "plaintext",
    }
    return mapping.get(path.suffix.lower(), "plaintext")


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


def _line_offsets(text: str) -> List[int]:
    """Return starting offset for each line."""
    offsets = [0]
    for idx, ch in enumerate(text):
        if ch == "\n":
            offsets.append(idx + 1)
    return offsets


def _lsp_position_to_offset(line: int, character: Optional[int], offsets: List[int], text: str) -> int:
    if line >= len(offsets):
        return len(text)
    base = offsets[line]
    if character is None:
        return base
    return min(base + character, len(text))


def spans_from_lsp_folding_ranges(text: str, ranges: List[Dict[str, object]]) -> List[Tuple[int, int]]:
    """Convert LSP folding ranges (line/character) into byte offsets."""
    offsets = _line_offsets(text)
    spans: List[Tuple[int, int]] = []
    for entry in ranges:
        if not isinstance(entry, dict):
            continue
        start_line = entry.get("startLine")
        end_line = entry.get("endLine")
        if not isinstance(start_line, int) or not isinstance(end_line, int):
            continue
        start_char = entry.get("startCharacter")
        end_char = entry.get("endCharacter")
        start = _lsp_position_to_offset(start_line, start_char if isinstance(start_char, int) else None, offsets, text)
        end = _lsp_position_to_offset(end_line, end_char if isinstance(end_char, int) else None, offsets, text)
        if end < start:
            start, end = end, start
        spans.append((start, end))
    return spans


def _extract_document_symbols(symbols: List[Dict[str, object]]) -> List[Dict[str, object]]:
    """Flatten nested DocumentSymbol results into a list with ranges."""
    flat: List[Dict[str, object]] = []
    stack = list(symbols)
    while stack:
        sym = stack.pop()
        if not isinstance(sym, dict):
            continue
        flat.append(sym)
        children = sym.get("children")
        if isinstance(children, list):
            stack.extend(children)
    return flat


def spans_from_lsp_document_symbols(text: str, symbols: List[Dict[str, object]]) -> List[Tuple[int, int]]:
    """Convert LSP document symbols into byte offsets."""
    offsets = _line_offsets(text)
    spans: List[Tuple[int, int]] = []
    for entry in _extract_document_symbols(symbols):
        rng = entry.get("range") or entry.get("selectionRange")
        if not isinstance(rng, dict):
            continue
        start_raw = rng.get("start")
        end_raw = rng.get("end")
        if not isinstance(start_raw, dict) or not isinstance(end_raw, dict):
            continue
        start_line = start_raw.get("line")
        end_line = end_raw.get("line")
        start_char = start_raw.get("character")
        end_char = end_raw.get("character")
        if not isinstance(start_line, int) or not isinstance(end_line, int):
            continue
        start = _lsp_position_to_offset(start_line, start_char if isinstance(start_char, int) else None, offsets, text)
        end = _lsp_position_to_offset(end_line, end_char if isinstance(end_char, int) else None, offsets, text)
        if end < start:
            start, end = end, start
        spans.append((start, end))
    return spans


def _capture_spans_via_lsp(
    file_path: Path,
    *,
    language_id: str,
    server_cmd: List[str],
    use_tcp: bool,
    host: Optional[str],
    port: Optional[int],
    prefer_symbols: bool = True,
) -> Optional[List[Tuple[int, int]]]:
    try:
        from rhizome.tools import lsp_capture
    except Exception:
        return None

    symbol_payload: Optional[Dict[str, object]]
    folding_payload: Optional[Dict[str, object]]
    try:
        symbol_payload = lsp_capture.capture_document_symbols(
            file_path,
            language_id=language_id,
            server_cmd=server_cmd,
            use_tcp=use_tcp,
            host_override=host,
            port_override=port,
        )
    except Exception:
        symbol_payload = None
    try:
        folding_payload = lsp_capture.capture_folding(
            file_path,
            language_id=language_id,
            server_cmd=server_cmd,
            use_tcp=use_tcp,
            host_override=host,
            port_override=port,
        )
    except Exception:
        folding_payload = None
    content = _normalize_text(file_path.read_text(encoding="utf-8"))
    if prefer_symbols and isinstance(symbol_payload, dict):
        symbols = symbol_payload.get("documentSymbols")
        if isinstance(symbols, list):
            spans = spans_from_lsp_document_symbols(content, symbols)
            if spans:
                return spans
    if isinstance(folding_payload, dict):
        ranges = folding_payload.get("foldingRanges")
        if isinstance(ranges, list):
            spans = spans_from_lsp_folding_ranges(content, ranges)
            if spans:
                return spans
    return []


def _pick_spans(
    content: str,
    *,
    preferred_spans: Optional[List[Tuple[int, int]]] = None,
    preferred_reason: Optional[Dict[str, str]] = None,
    preferred_role: Optional[Dict[str, object]] = None,
    max_lines: int = 80,
    prefer_blank_lines: bool = True,
) -> Tuple[List[Tuple[int, int]], Dict[str, str], Optional[Dict[str, object]]]:
    """Prefer provided spans (LSP/folding) else fallback to structured heuristics."""
    if preferred_spans:
        ordered = sorted(preferred_spans, key=lambda span: (span[0], span[1]))
        return ordered, preferred_reason or {"reason_kind": "symbol", "source": "lsp", "rule_id": "documentSymbol"}, preferred_role

    if prefer_blank_lines:
        spans = _split_by_blank_lines(content)
        if spans:
            return spans, {"reason_kind": "heuristic", "source": "heuristic", "rule_id": "blank_line_split"}, preferred_role
    spans = _split_by_lines(content, max_lines=max_lines)
    if spans:
        return spans, {"reason_kind": "heuristic", "source": "heuristic", "rule_id": "line_limit"}, preferred_role
    return [(0, len(content))], {"reason_kind": "heuristic", "source": "heuristic", "rule_id": "full_document"}, preferred_role


def segment_text(
    content: str,
    *,
    doc_identity: str,
    projection_origin: str = "markdown",
    max_lines: int = 80,
    prefer_blank_lines: bool = True,
    preferred_spans: Optional[List[Tuple[int, int]]] = None,
    preferred_reason: Optional[Dict[str, str]] = None,
    preferred_role: Optional[Dict[str, object]] = None,
) -> List[Chunk]:
    """Produce deterministic chunks from content (LSP placeholder + heuristic fallback)."""
    normalized = _normalize_text(content)
    spans, reason_template, role_template = _pick_spans(
        normalized,
        preferred_spans=preferred_spans,
        preferred_reason=preferred_reason,
        preferred_role=preferred_role,
        max_lines=max_lines,
        prefer_blank_lines=prefer_blank_lines,
    )
    chunks: List[Chunk] = []
    for start, end in spans:
        text = normalized[start:end]
        chunk_id = _derive_chunk_id(doc_identity, projection_origin, start, end, text)
        reason = ChunkReason(
            reason_kind=reason_template.get("reason_kind", "heuristic"),
            source=reason_template.get("source", "heuristic"),
            rule_id=reason_template.get("rule_id"),
            label=reason_template.get("label"),
            start=start,
            end=end,
            message=reason_template.get("message"),
            provenance=reason_template.get("provenance"),
            confidence=reason_template.get("confidence"),
        )
        semantic_role = None
        if role_template:
            semantic_role = {
                "kind": role_template.get("kind"),
                "level": role_template.get("level"),
                "label": role_template.get("label"),
                "scope": role_template.get("scope"),
            }
        chunks.append(Chunk(chunk_id=chunk_id, start=start, end=end, text=text, semantic_role=semantic_role, reasons=[reason]))
    return chunks


def chunk_file(
    path: Path,
    *,
    projection_origin: str = "markdown",
    doc_identity: str | None = None,
    max_lines: int = 80,
    prefer_blank_lines: bool = True,
    preferred_spans: Optional[List[Tuple[int, int]]] = None,
    preferred_reason: Optional[Dict[str, str]] = None,
    preferred_role: Optional[Dict[str, object]] = None,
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
        preferred_reason=preferred_reason,
        preferred_role=preferred_role,
    )


def validate_chunks(chunks: List[Chunk]) -> None:
    """Validate chunk invariants: no chunk_id reuse for divergent spans/roles; overlap only when roles differ."""
    by_id: Dict[str, Chunk] = {}
    for chunk in chunks:
        prior = by_id.get(chunk.chunk_id)
        if prior:
            if prior.start != chunk.start or prior.end != chunk.end or prior.semantic_role != chunk.semantic_role:
                raise ValueError(f"chunk_id reused with different span/role: {chunk.chunk_id}")
        else:
            by_id[chunk.chunk_id] = chunk

    # Overlap rules: identical role (including None) cannot overlap.
    by_role: Dict[str, Tuple[int, int]] = {}
    for chunk in chunks:
        role_key = json.dumps(chunk.semantic_role or {}, sort_keys=True)
        # track max end per role as we sweep
        if role_key in by_role:
            prev_start, prev_end = by_role[role_key]
            if not (chunk.start >= prev_end or prev_start >= chunk.end):
                raise ValueError(
                    f"overlapping chunks share semantic_role {chunk.semantic_role}: {chunk.start}-{chunk.end} vs {prev_start}-{prev_end}"
                )
            # keep earliest start, latest end for coarse overlap tracking
            by_role[role_key] = (min(prev_start, chunk.start), max(prev_end, chunk.end))
        else:
            by_role[role_key] = (chunk.start, chunk.end)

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
    parser.add_argument(
        "--folding-ranges",
        type=Path,
        help="Optional JSON file of LSP folding ranges to derive spans (line/character positions).",
    )
    parser.add_argument(
        "--semantic-role-kind",
        help="Optional semantic role kind to attach to chunks (e.g., section, list); defaults inferred for symbols.",
    )
    parser.add_argument(
        "--lsp-mode",
        choices=["symbols", "folding"],
        default="symbols",
        help="Which LSP signal to prefer when capturing spans (default: document symbols).",
    )
    parser.add_argument(
        "--lsp-server",
        default="marksman server",
        help="Command to run for automatic folding range capture when spans are not provided (default: marksman server).",
    )
    parser.add_argument("--lsp-language-id", help="LanguageId to send during LSP capture (default inferred from file extension).")
    parser.add_argument("--lsp-host", help="Override TCP host if the server requires --tcp.")
    parser.add_argument("--lsp-port", type=int, help="Override TCP port if the server requires --tcp.")
    parser.add_argument("--lsp-tcp", action="store_true", help="Use TCP transport for the LSP capture server.")
    parser.add_argument(
        "--no-lsp",
        action="store_true",
        help="Disable automatic LSP capture; rely on provided spans or fallbacks.",
    )
    args = parser.parse_args(argv)

    preferred_spans: Optional[List[Tuple[int, int]]] = None
    preferred_reason: Optional[Dict[str, str]] = None
    preferred_role: Optional[Dict[str, object]] = None
    if args.spans:
        span_data = json.loads(args.spans.read_text(encoding="utf-8"))
        preferred_spans = [
            (entry["start"], entry["end"])
            for entry in span_data
            if isinstance(entry, dict) and isinstance(entry.get("start"), int) and isinstance(entry.get("end"), int)
        ]
        preferred_reason = {"reason_kind": "manual", "source": "user", "rule_id": "provided_spans"}
        preferred_role = {"kind": args.semantic_role_kind} if args.semantic_role_kind else None
    elif args.folding_ranges:
        folding_data = json.loads(args.folding_ranges.read_text(encoding="utf-8"))
        if isinstance(folding_data, dict) and "foldingRanges" in folding_data:
            folding_data = folding_data["foldingRanges"]
        if isinstance(folding_data, list):
            # Will convert per file below; store raw for now.
            preferred_spans = None
            preferred_reason = {"reason_kind": "folding", "source": "lsp", "rule_id": "foldingRange"}
            preferred_role = {"kind": args.semantic_role_kind} if args.semantic_role_kind else None
        else:
            folding_data = None

    all_chunks: List[dict] = []
    server_cmd = shlex.split(args.lsp_server) if args.lsp_server else []
    server_provenance = {"tool": server_cmd[0]} if server_cmd else None
    role_for_symbols = {"kind": args.semantic_role_kind or "section", "scope": "lsp"} if args.lsp_mode == "symbols" else None
    for file_path in sorted(args.files, key=lambda p: str(p)):
        spans_for_file = preferred_spans
        reason_for_file = preferred_reason
        role_for_file = preferred_role
        if args.folding_ranges:
            raw = json.loads(args.folding_ranges.read_text(encoding="utf-8"))
            ranges = raw.get("foldingRanges") if isinstance(raw, dict) else raw
            if isinstance(ranges, list):
                content = file_path.read_text(encoding="utf-8")
                spans_for_file = spans_from_lsp_folding_ranges(_normalize_text(content), ranges)
                reason_for_file = {"reason_kind": "folding", "source": "lsp", "rule_id": "foldingRange", "provenance": server_provenance}
                role_for_file = {"kind": args.semantic_role_kind or "folding", "scope": "lsp"}
        if spans_for_file is None and not args.no_lsp and server_cmd:
            language_id = _infer_language_id(file_path, args.lsp_language_id)
            spans_for_file = _capture_spans_via_lsp(
                file_path,
                language_id=language_id,
                server_cmd=server_cmd,
                use_tcp=args.lsp_tcp,
                host=args.lsp_host,
                port=args.lsp_port,
                prefer_symbols=args.lsp_mode == "symbols",
            )
            reason_for_file = {
                "reason_kind": "symbol" if args.lsp_mode == "symbols" else "folding",
                "source": "lsp",
                "rule_id": "documentSymbol" if args.lsp_mode == "symbols" else "foldingRange",
                "provenance": server_provenance,
            }
            role_for_file = role_for_symbols if args.lsp_mode == "symbols" else {"kind": args.semantic_role_kind or "folding", "scope": "lsp"}
            if spans_for_file == []:
                print(f"[chunker] LSP capture returned no spans for {file_path}; falling back to heuristics.", file=sys.stderr)
        chunks = chunk_file(
            file_path,
            projection_origin=args.projection_origin,
            doc_identity=args.doc_identity or str(file_path),
            preferred_spans=spans_for_file,
            preferred_reason=reason_for_file,
            preferred_role=role_for_file,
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
