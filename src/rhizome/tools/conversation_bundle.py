"""CLI for projecting conversation transcripts into events."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from rhizome.conversation.projection import project_transcript
from rhizome.event_log import append_events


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

    if args.mode == "events":
        events = project_transcript(args.md, mode="events")
        written = append_events(args.out, events)  # type: ignore[arg-type]
        print(f"appended {len(written)} events to {args.out}")
    else:
        bundle = project_transcript(args.md, mode="structural")
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")
        node_count = len(bundle.get("nodes", [])) if isinstance(bundle, dict) else "?"
        edge_count = len(bundle.get("edges", [])) if isinstance(bundle, dict) else "?"
        print(f"wrote structural bundle ({node_count} nodes, {edge_count} edges) to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
