from __future__ import annotations

import os
from pathlib import Path

import pytest

from rhizome.jj_snapshot_store import load_snapshot_bytes, store_snapshot_bytes, SnapshotStorageError


def test_store_and_load_roundtrip(tmp_path: Path) -> None:
    snapshot_id = "rh:snap:abcd" + "1" * 60
    payload = b"hello-world"

    store_snapshot_bytes(snapshot_id, payload, store_root=tmp_path)
    loaded = load_snapshot_bytes(snapshot_id, store_root=tmp_path)

    assert loaded == payload
    # verify fanout layout
    digest = snapshot_id.split(":", 2)[-1]
    assert (tmp_path / digest[:2] / digest[2:]).exists()


def test_store_rejects_different_content(tmp_path: Path) -> None:
    snapshot_id = "rh:snap:" + "2" * 64
    payload = b"first"
    store_snapshot_bytes(snapshot_id, payload, store_root=tmp_path)

    with pytest.raises(SnapshotStorageError):
        store_snapshot_bytes(snapshot_id, b"second", store_root=tmp_path)


def test_load_missing_snapshot(tmp_path: Path) -> None:
    snapshot_id = "rh:snap:" + "3" * 64
    with pytest.raises(SnapshotStorageError):
        load_snapshot_bytes(snapshot_id, store_root=tmp_path)
