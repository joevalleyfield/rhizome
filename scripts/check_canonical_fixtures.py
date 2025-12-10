"""Recompute canonical snapshot/epoch fixtures to detect drift.

Run: python scripts/check_canonical_fixtures.py
"""

from __future__ import annotations

import json
import pathlib
import sys

from rhizome.canonical_snapshot import (
    canonicalize_epoch_header,
    canonicalize_snapshot,
    epoch_id_from_header,
    snapshot_id_from_snapshot,
)

FIXTURE_DIR = pathlib.Path(__file__).parent.parent / "tests" / "data" / "canonical_snapshots"


def _check_snapshot(path: pathlib.Path) -> list[str]:
    data = json.loads(path.read_text())
    canonical_bytes = canonicalize_snapshot(data["snapshot"], data["canonical_version"])
    snapshot_id = snapshot_id_from_snapshot(data["snapshot"], data["canonical_version"])
    problems: list[str] = []
    if canonical_bytes.decode("utf-8") != data["canonical_bytes"]:
        problems.append(f"{path.name}: canonical bytes drift")
    if snapshot_id != data["snapshot_id"]:
        problems.append(f"{path.name}: snapshot_id drift")
    return problems


def _check_epoch(path: pathlib.Path) -> list[str]:
    data = json.loads(path.read_text())
    canonical_bytes = canonicalize_epoch_header(data["epoch_header"], data["canonical_version"])
    epoch_id = epoch_id_from_header(data["epoch_header"], data["canonical_version"])
    problems: list[str] = []
    if canonical_bytes.decode("utf-8") != data["canonical_bytes"]:
        problems.append(f"{path.name}: canonical bytes drift")
    if epoch_id != data["epoch_id"]:
        problems.append(f"{path.name}: epoch_id drift")
    return problems


def main() -> int:
    problems: list[str] = []
    for path in sorted(FIXTURE_DIR.glob("*.json")):
        if "snapshot" in path.name:
            problems.extend(_check_snapshot(path))
        elif "epoch" in path.name:
            problems.extend(_check_epoch(path))
    if problems:
        for problem in problems:
            print(problem)
        return 1
    print("Canonical fixtures match expected bytes and IDs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
