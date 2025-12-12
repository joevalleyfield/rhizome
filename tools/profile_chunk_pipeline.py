"""Lightweight profiler for chunker + chunk event replay.

Usage:
  python -m tools.profile_chunk_pipeline path1.md [path2 ...] --projection-origin markdown

Reports timing for chunking and reducer replay to inform perf gate budgets.
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path
from typing import List, Optional

from rhizome.tools import chunker
from rhizome.event_log import EventLogEntry
from rhizome.graph import BackboneGraph, apply_event


def profile_content(content: str, doc_identity: str, projection_origin: str) -> dict:
    start = time.perf_counter()
    chunks = chunker.segment_text(
        content,
        doc_identity=doc_identity,
        projection_origin=projection_origin,
    )
    chunk_time = time.perf_counter() - start

    graph = BackboneGraph()
    events: List[EventLogEntry] = []
    for idx, ch in enumerate(chunks):
        events.append(
            EventLogEntry(
                id=f"evt-{idx}",
                ts="2024-01-01T00:00:00Z",
                type="chunk_created",
                actor=None,
                context=None,
                metadata=None,
                prev=None,
                hash="",
                payload={
                    "doc_identity": doc_identity,
                    "projection_origin": projection_origin,
                    "chunk": ch.to_dict(),
                },
                source_path=None,
                line_number=None,
            )
        )
    start_replay = time.perf_counter()
    for evt in events:
        apply_event(graph, evt)
    replay_time = time.perf_counter() - start_replay

    return {
        "file": doc_identity,
        "size_bytes": len(content.encode("utf-8")),
        "chunks": len(chunks),
        "chunk_time_s": chunk_time,
        "replay_time_s": replay_time,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Profile chunker + chunk event replay")
    parser.add_argument("files", nargs="+", type=Path, help="Files to profile")
    parser.add_argument("--projection-origin", default="markdown", help="Projection origin label")
    parser.add_argument(
        "--synthetic-kb",
        type=int,
        action="append",
        help="Optional synthetic in-memory doc size (KB) to profile (e.g., --synthetic-kb 100).",
    )
    args = parser.parse_args(argv)

    for path in args.files:
        content = path.read_text(encoding="utf-8")
        stats = profile_content(content, path.name, args.projection_origin)
        print(
            f"{stats['file']}: size={stats['size_bytes']} bytes, chunks={stats['chunks']}, "
            f"chunk_time={stats['chunk_time_s']*1000:.1f}ms, replay_time={stats['replay_time_s']*1000:.1f}ms"
        )
    if args.synthetic_kb:
        for kb in args.synthetic_kb:
            size_bytes = kb * 1024
            para = "Synthetic paragraph for profiling.\n\n"
            repeats = max(1, size_bytes // len(para))
            content = para * repeats
            stats = profile_content(content, f"synthetic_{kb}kb.md", args.projection_origin)
            print(
                f"{stats['file']}: size={stats['size_bytes']} bytes, chunks={stats['chunks']}, "
                f"chunk_time={stats['chunk_time_s']*1000:.1f}ms, replay_time={stats['replay_time_s']*1000:.1f}ms"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
