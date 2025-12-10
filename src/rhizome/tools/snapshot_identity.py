"""CLI helper to inspect snapshot/epoch identity and rewrite resolution."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable, List

from rhizome.canonical_snapshot import snapshot_identity
from rhizome.snapshot import load_snapshot
from rhizome.snapshot_resolver import apply_manifest, resolve_snapshot_id


def _load_manifest(path: Path) -> Iterable:
    data = json.loads(path.read_text(encoding="utf-8"))
    return apply_manifest(data)


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Inspect snapshot identity and resolution")
    parser.add_argument("--snapshot", type=Path, required=True, help="Path to snapshot JSON")
    parser.add_argument(
        "--rewrite-manifest",
        type=Path,
        action="append",
        default=[],
        help="Optional rewrite manifest JSON (can be repeated)",
    )
    args = parser.parse_args(argv)

    snapshot = load_snapshot(args.snapshot)
    identity = snapshot_identity(snapshot.to_dict())  # type: ignore[attr-defined]

    snapshot_id = identity["snapshot_id"]
    manifests = []
    for manifest_path in args.rewrite_manifest:
        manifests.extend(_load_manifest(manifest_path))
    resolved_id = resolve_snapshot_id(snapshot_id, manifests)

    print(f"Snapshot: {args.snapshot}")
    print(f"SnapshotId: {snapshot_id}")
    if args.rewrite_manifest:
        print(f"Resolved SnapshotId: {resolved_id}")
    print(f"Canonical bytes: {identity['canonical_bytes']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
