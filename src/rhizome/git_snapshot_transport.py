"""Optional Git blob transport for snapshots.

Snapshots remain keyed semantically by SnapshotId; Git object IDs are incidental
and used only for transport/dedupe. These helpers write/read blobs in a Git
repository while maintaining a mapping from SnapshotId to the Git object ID.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Optional

from rhizome.jj_snapshot_store import _strip_prefix

class GitSnapshotTransportError(RuntimeError):
    """Raised when Git snapshot transport operations fail."""


def _run_git(args: list[str], *, git_dir: Path, stdin_bytes: Optional[bytes] = None) -> subprocess.CompletedProcess[bytes]:
    """Run a git command in plumbing mode and return the completed process."""

    env = {**os.environ, "GIT_DIR": str(git_dir)}
    result = subprocess.run(
        ["git", *args],
        input=stdin_bytes,
        env={**env, **dict()},
        check=False,
        capture_output=True,
    )
    if result.returncode != 0:
        raise GitSnapshotTransportError(
            f"git {' '.join(args)} failed: {result.stderr.decode().strip() or result.stdout.decode().strip()}"
        )
    return result


def _mapping_path(git_dir: Path, snapshot_id: str) -> Path:
    digest = _strip_prefix(snapshot_id)
    return git_dir / "rhizome" / "snapshots" / digest


def write_snapshot_to_git(snapshot_id: str, data_bytes: bytes, *, git_dir: Optional[Path] = None) -> str:
    """Write snapshot bytes as a Git blob and record mapping from SnapshotId to Git oid."""

    git_dir = git_dir or Path(".git")
    git_dir.mkdir(parents=True, exist_ok=True)

    result = _run_git(["hash-object", "-w", "--stdin"], git_dir=git_dir, stdin_bytes=data_bytes)
    oid = result.stdout.decode().strip()
    mapping_path = _mapping_path(git_dir, snapshot_id)
    mapping_path.parent.mkdir(parents=True, exist_ok=True)
    if mapping_path.exists():
        existing = mapping_path.read_text(encoding="utf-8").strip()
        if existing != oid:
            raise GitSnapshotTransportError(
                f"SnapshotId {snapshot_id} already mapped to different Git oid {existing}"
            )
    else:
        mapping_path.write_text(oid, encoding="utf-8")
    return oid


def read_snapshot_from_git(snapshot_id: str, *, git_dir: Optional[Path] = None) -> bytes:
    """Read snapshot bytes via SnapshotId → Git oid mapping, if present."""

    git_dir = git_dir or Path(".git")
    mapping_path = _mapping_path(git_dir, snapshot_id)
    if not mapping_path.exists():
        raise GitSnapshotTransportError(f"No Git mapping found for SnapshotId {snapshot_id}")
    oid = mapping_path.read_text(encoding="utf-8").strip()
    result = _run_git(["cat-file", "-p", oid], git_dir=git_dir)
    return result.stdout
