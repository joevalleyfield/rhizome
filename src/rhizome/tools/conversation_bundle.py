"""CLI for projecting conversation transcripts into events."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from rhizome.conversation.projection import project_transcript


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Project a conversation transcript")
    parser.add_argument("--md", required=True, type=Path, help="Path to transcript markdown")
    parser.add_argument("--out", required=True, type=Path, help="Path to write projected events (JSON)")
    parser.add_argument(
        "--mode",
        choices=["events", "structural"],
        default="structural",
        help="Projection mode: structural nodes/edges (default) or append_message events",
    )

    args = parser.parse_args(argv)

    bundle_or_events = project_transcript(args.md, mode=args.mode)  # type: ignore[arg-type]

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(bundle_or_events, indent=2, ensure_ascii=False), encoding="utf-8")
    if isinstance(bundle_or_events, list):
        print(f"wrote {len(bundle_or_events)} events to {args.out}")
    else:
        node_count = len(bundle_or_events.get("nodes", [])) if isinstance(bundle_or_events, dict) else "?"
        edge_count = len(bundle_or_events.get("edges", [])) if isinstance(bundle_or_events, dict) else "?"
        print(f"wrote structural bundle ({node_count} nodes, {edge_count} edges) to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
