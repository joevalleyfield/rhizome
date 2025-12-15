"""Event log CLI.

Usage (module mode)::

    python -m rhizome.tools.event_log append --log events.jsonl < event.json
    python -m rhizome.tools.event_log replay --log events.jsonl

This CLI is intentionally thin and delegates all semantics to
``rhizome.event_log``.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from rhizome.event_log import replay_events
from rhizome.tools.recompute import apply_batch

TOOL_NAME = "event_log_cli"
TOOL_VERSION = "0.1.0"

def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="rhizome.tools.event_log")
    subparsers = parser.add_subparsers(dest="command", required=True)

    append_parser = subparsers.add_parser("append", help="append a JSON event to a log")
    append_parser.add_argument("--log", type=Path, required=True, help="path to JSONL log file")
    append_parser.add_argument("--actor", help="actor to stamp on appended events")

    replay_parser = subparsers.add_parser("replay", help="replay events from a log")
    replay_parser.add_argument("--log", type=Path, required=True, help="path to JSONL log file")

    return parser


def _cmd_append(log_path: Path, actor: str | None) -> int:
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            print("no event provided on stdin", file=sys.stderr)
            return 1
        event = json.loads(raw)
    except json.JSONDecodeError as exc:  # pragma: no cover - trivial error path
        print(f"invalid JSON: {exc}", file=sys.stderr)
        return 1

    if not isinstance(event, dict):  # pragma: no cover - guardrail
        print("event must be a JSON object", file=sys.stderr)
        return 1

    stamped = dict(event)
    stamped["actor"] = actor or TOOL_NAME
    metadata = stamped.get("metadata") or {}
    if not isinstance(metadata, dict):  # pragma: no cover - guardrail
        print("event metadata must be an object", file=sys.stderr)
        return 1
    metadata.setdefault("tool", TOOL_NAME)
    metadata.setdefault("version", TOOL_VERSION)
    stamped["metadata"] = metadata

    result = apply_batch(log_path, [stamped], preview=False, allowed_actors=[stamped["actor"]])
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result.get("status") == "ok" else 1


def _cmd_replay(log_path: Path) -> int:
    for entry in replay_events(log_path):
        print(json.dumps(entry.to_dict(), ensure_ascii=False))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "append":
        return _cmd_append(args.log, args.actor)
    if args.command == "replay":
        return _cmd_replay(args.log)
    parser.error(f"unknown command: {args.command}")
    return 1


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
