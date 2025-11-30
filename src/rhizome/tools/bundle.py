"""CLI for bundle operations: load, provenance (sublog), view."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from rhizome.bundles import bundle_to_event_sublog, load_bundle


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Bundle utilities")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sublog_p = sub.add_parser(
        "provenance", help="Filter an event log to bundle-related events (provenance slice)"
    )
    sublog_p.add_argument("--bundle", required=True, type=Path, help="Path to bundle YAML")
    sublog_p.add_argument("--log", required=True, type=Path, help="Path to events.jsonl")
    sublog_p.add_argument("--out", required=True, type=Path, help="Path to write filtered sublog JSONL")

    args = parser.parse_args(argv)

    if args.cmd == "provenance":
        bundle = load_bundle(args.bundle)
        sublog = bundle_to_event_sublog(bundle, args.log)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("w", encoding="utf-8") as f:
            for event in sublog:
                f.write(json.dumps(event.to_dict(), ensure_ascii=False))
                f.write("\n")
        print(f"wrote {len(sublog)} events to {args.out}")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
