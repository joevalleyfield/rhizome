"""CLI to emit porcelain chunk events and trigger recompute."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List

from rhizome.porcelain import reload
from rhizome.porcelain.events import chunk_edit_event


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Emit porcelain chunk events and trigger recompute.")
    parser.add_argument("--log", type=Path, required=True, help="Path to events.jsonl")
    parser.add_argument("--doc", required=True, help="Document identity")
    parser.add_argument("--origin", default="markdown", help="Projection origin")
    parser.add_argument("--chunk-id", required=True, help="Chunk id to replace")
    parser.add_argument("--start", type=int, required=True, help="Chunk start")
    parser.add_argument("--end", type=int, required=True, help="Chunk end")
    parser.add_argument("--text", required=True, help="Chunk text")
    parser.add_argument("--role-kind", required=True, help="Semantic role kind")
    parser.add_argument("--role-scope", default="markdown", help="Semantic role scope")
    parser.add_argument("--actor", required=True, help="Actor emitting the event")
    parser.add_argument("--tool", required=True, help="Tool name for provenance")
    parser.add_argument("--version", required=True, help="Tool version for provenance")
    parser.add_argument("--preview", action="store_true", help="Validate without appending")
    parser.add_argument("--quarantine", type=Path, help="Quarantine file for rejected batches")
    parser.add_argument("--allow-actor", action="append", dest="allowed_actors", help="Restrict to these actors")
    parser.add_argument("--allow-tool", action="append", dest="allowed_tools", help="Restrict to these tools")
    args = parser.parse_args(argv)

    event = chunk_edit_event(
        doc_identity=args.doc,
        projection_origin=args.origin,
        chunk_id=args.chunk_id,
        start=args.start,
        end=args.end,
        text=args.text,
        semantic_role={"kind": args.role_kind, "scope": args.role_scope},
        reasons=[{"reason_kind": "manual", "source": "porcelain", "rule_id": "edit", "start": args.start, "end": args.end}],
        actor=args.actor,
        tool=args.tool,
        version=args.version,
    )

    result = reload.emit_and_recompute(
        args.log,
        [event],
        preview=args.preview,
        quarantine=args.quarantine,
        allowed_actors=args.allowed_actors,
        allowed_tools=args.allowed_tools,
    )
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result.get("status") == "ok" else 1


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
