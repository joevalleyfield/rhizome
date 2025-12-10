from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from rhizome.git_snapshot_transport import (
    GitSnapshotTransportError,
    read_snapshot_from_git,
    write_snapshot_to_git,
)


def _init_repo(repo_root: Path) -> Path:
    subprocess.run(["git", "init", repo_root], check=True, capture_output=True)
    return repo_root / ".git"


def test_git_transport_roundtrip(tmp_path: Path) -> None:
    git_dir = _init_repo(tmp_path / "repo")
    snapshot_id = "rh:snap:" + "a" * 64
    payload = b"hello-git-transport"

    oid = write_snapshot_to_git(snapshot_id, payload, git_dir=git_dir)
    assert oid

    loaded = read_snapshot_from_git(snapshot_id, git_dir=git_dir)
    assert loaded == payload


def test_git_transport_rejects_divergent_mapping(tmp_path: Path) -> None:
    git_dir = _init_repo(tmp_path / "repo")
    snapshot_id = "rh:snap:" + "b" * 64
    payload = b"first"
    write_snapshot_to_git(snapshot_id, payload, git_dir=git_dir)

    with pytest.raises(GitSnapshotTransportError):
        write_snapshot_to_git(snapshot_id, b"second", git_dir=git_dir)


def test_git_transport_missing_mapping(tmp_path: Path) -> None:
    git_dir = _init_repo(tmp_path / "repo")
    snapshot_id = "rh:snap:" + "c" * 64

    with pytest.raises(GitSnapshotTransportError):
        read_snapshot_from_git(snapshot_id, git_dir=git_dir)
