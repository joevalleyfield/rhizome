"""CLI for projecting conversation transcripts into events."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from rhizome.conversation.projection import ConversationParseError, project_openai_json, project_transcript
from rhizome.tools.recompute import apply_batch

TOOL_NAME = "conversation_bundle"
TOOL_VERSION = "0.1.0"

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Project a conversation transcript")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--md", type=Path, help="Path to transcript markdown")
    source.add_argument("--json", type=Path, help="Path to OpenAI transcript JSON")
    parser.add_argument("--out", required=True, type=Path, help="Path to write projected events (JSON)")
    parser.add_argument(
        "--mode",
        choices=["events", "structural"],
        default="structural",
        help="Projection mode: structural nodes/edges (default) or append_message events",
    )
    parser.add_argument("--actor", help="Actor emitting events (events mode)")
    parser.add_argument("--raw-out", type=Path, help="Path to store the raw JSON export")

    args = parser.parse_args(argv)

    try:
        if args.json:
            if args.raw_out is None:
                args.raw_out = args.out.with_suffix(args.out.suffix + ".raw.json")
            args.raw_out.parent.mkdir(parents=True, exist_ok=True)
            args.raw_out.write_text(args.json.read_text(encoding="utf-8"), encoding="utf-8")
            if args.mode == "events":
                events = project_openai_json(args.json, mode="events")
            else:
                bundle = project_openai_json(args.json, mode="structural")
        else:
            if args.mode == "events":
                events = project_transcript(args.md, mode="events")
            else:
                bundle = project_transcript(args.md, mode="structural")
    except ConversationParseError as exc:
        print(f"error: {exc}", file=sys.stderr)
        context = exc.format_context()
        if context:
            print(context, file=sys.stderr)
        return 1

    if args.mode == "events":
        stamped: list[dict] = []
        for raw in events:
            event = dict(raw)
            event["actor"] = args.actor or TOOL_NAME
            metadata = event.get("metadata") or {}
            if not isinstance(metadata, dict):
                raise ValueError("event metadata must be an object")
            metadata.setdefault("tool", TOOL_NAME)
            metadata.setdefault("version", TOOL_VERSION)
            event["metadata"] = metadata
            stamped.append(event)
        result = apply_batch(args.out, stamped, preview=False)
        if result.get("status") != "ok":
            print(json.dumps(result, ensure_ascii=False))
            return 1
        print(json.dumps({"status": "ok", "applied": result.get("applied", len(stamped)), "log": str(args.out)}, ensure_ascii=False))
    else:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")
        node_count = len(bundle.get("nodes", [])) if isinstance(bundle, dict) else "?"
        edge_count = len(bundle.get("edges", [])) if isinstance(bundle, dict) else "?"
        print(f"wrote structural bundle ({node_count} nodes, {edge_count} edges) to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
