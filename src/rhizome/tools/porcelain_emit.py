"""CLI to emit porcelain chunk events and trigger recompute."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List

from rhizome.porcelain import reload
from rhizome.porcelain.gate import RecomputeGate
from rhizome.porcelain.events import chunk_edit_event


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Emit porcelain chunk events and trigger recompute.")
    parser.add_argument("--log", type=Path, required=True, help="Path to events.jsonl")
    parser.add_argument("--doc", required=True, help="Document identity")
    parser.add_argument("--origin", default="markdown", help="Projection origin")
    sub = parser.add_subparsers(dest="cmd", required=True)

    edit = sub.add_parser("edit", help="Emit a chunk edit/replacement event")
    edit.add_argument("--chunk-id", required=True, help="Chunk id to replace")
    edit.add_argument("--start", type=int, required=True, help="Chunk start")
    edit.add_argument("--end", type=int, required=True, help="Chunk end")
    edit.add_argument("--text", required=True, help="Chunk text")
    edit.add_argument("--role-kind", required=True, help="Semantic role kind")
    edit.add_argument("--role-scope", default="markdown", help="Semantic role scope")
    edit.add_argument("--allow-actor", action="append", dest="allowed_actors", help="Restrict to these actors")
    edit.add_argument("--allow-tool", action="append", dest="allowed_tools", help="Restrict to these tools")

    relabel = sub.add_parser("relabel", help="Relabel an existing chunk_id")
    relabel.add_argument("--chunk-id", required=True, help="Chunk id to relabel")
    relabel.add_argument("--start", type=int, required=True, help="Chunk start")
    relabel.add_argument("--end", type=int, required=True, help="Chunk end")
    relabel.add_argument("--text", required=True, help="Chunk text")
    relabel.add_argument("--role-kind", required=True, help="New semantic role kind")
    relabel.add_argument("--role-scope", default="markdown", help="New semantic role scope")
    relabel.add_argument("--allow-actor", action="append", dest="allowed_actors", help="Restrict to these actors")
    relabel.add_argument("--allow-tool", action="append", dest="allowed_tools", help="Restrict to these tools")

    parser.add_argument("--actor", required=True, help="Actor emitting the event")
    parser.add_argument("--tool", required=True, help="Tool name for provenance")
    parser.add_argument("--version", required=True, help="Tool version for provenance")
    parser.add_argument("--preview", action="store_true", help="Validate without appending")
    parser.add_argument("--quarantine", type=Path, help="Quarantine file for rejected batches")
    parser.add_argument(
        "--reload-channel",
        type=Path,
        help="Optional reload signal channel (JSONL) to notify other clients",
    )
    parser.add_argument(
        "--debounce-ms",
        type=int,
        default=0,
        help="Optional debounce window for batching porcelain emits",
    )
    args = parser.parse_args(argv)

    events: list[dict[str, object]] = []
    if args.cmd == "edit":
        events.append(
            chunk_edit_event(
                doc_identity=args.doc,
                projection_origin=args.origin,
                chunk_id=args.chunk_id,
                start=args.start,
                end=args.end,
                text=args.text,
                semantic_role={"kind": args.role_kind, "scope": args.role_scope},
                reasons=[
                    {
                        "reason_kind": "manual",
                        "source": "porcelain",
                        "rule_id": "edit",
                        "start": args.start,
                        "end": args.end,
                    }
                ],
                actor=args.actor,
                tool=args.tool,
                version=args.version,
            )
        )
    elif args.cmd == "relabel":
        from rhizome.tools.chunker import Chunk
        from rhizome.porcelain.events import chunk_relabel_event

        chunk = Chunk(
            chunk_id=args.chunk_id,
            start=args.start,
            end=args.end,
            text=args.text,
            semantic_role={"kind": args.role_kind, "scope": args.role_scope},
            reasons=[],
        )
        events.append(
            chunk_relabel_event(
                doc_identity=args.doc,
                projection_origin=args.origin,
                chunk=chunk,
                new_role={"kind": args.role_kind, "scope": args.role_scope},
                actor=args.actor,
                tool=args.tool,
                version=args.version,
            )
        )
    else:  # pragma: no cover - guarded by argparse required=True
        parser.error(f"unknown command {args.cmd}")

    gate = RecomputeGate(
        args.log,
        debounce_ms=max(args.debounce_ms, 0),
        reload_channel=args.reload_channel,
    )
    result = gate.submit(
        args.doc,
        args.origin,
        events,
        preview=args.preview,
        quarantine=args.quarantine,
        allowed_actors=getattr(args, "allowed_actors", None),
        allowed_tools=getattr(args, "allowed_tools", None),
    )
    drained = gate.drain()
    if result.get("status") == "queued" and drained:
        result = drained[-1]
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result.get("status") == "ok" else 1


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
