from __future__ import annotations

from rhizome.snapshot_resolver import RewriteEntry, apply_manifest, resolve_snapshot_id


def test_resolve_single_mapping() -> None:
    manifests = [RewriteEntry("old1", "new1")]
    assert resolve_snapshot_id("old1", manifests) == "new1"
    assert resolve_snapshot_id("unmapped", manifests) == "unmapped"


def test_resolve_multi_hop_chain() -> None:
    manifests = [
        RewriteEntry("old1", "mid1"),
        RewriteEntry("mid1", "new1"),
    ]
    assert resolve_snapshot_id("old1", manifests) == "new1"


def test_resolve_cycle_returns_current() -> None:
    manifests = [
        RewriteEntry("a", "b"),
        RewriteEntry("b", "a"),
    ]
    assert resolve_snapshot_id("a", manifests) == "a"


def test_apply_manifest_parses_entries() -> None:
    manifest = {
        "entries": [
            {"old_snapshot_id": "old1", "new_snapshot_id": "new1"},
            {"old_snapshot_id": "old2", "new_snapshot_id": "new2", "metadata": {"reason": "squash"}},
            {"old_snapshot_id": "", "new_snapshot_id": "skip"},  # invalid
        ]
    }
    entries = list(apply_manifest(manifest))
    assert entries[0].old_snapshot_id == "old1"
    assert entries[1].metadata == {"reason": "squash"}
