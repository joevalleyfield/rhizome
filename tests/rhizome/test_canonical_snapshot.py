import json
import math
import pathlib

import pytest

from rhizome.canonical_snapshot import (
    CANONICAL_VERSION,
    CanonicalSerializationError,
    canonicalize_epoch_header,
    canonicalize_snapshot,
    epoch_id_from_header,
    snapshot_id_from_snapshot,
)

FIXTURE_DIR = pathlib.Path(__file__).parent.parent / "data" / "canonical_snapshots"


def _load_fixture(name: str) -> dict:
    return json.loads((FIXTURE_DIR / name).read_text())


def test_snapshot_fixture_matches_expected_bytes_and_id() -> None:
    fixture = _load_fixture("v1_snapshot_basic.json")
    canonical_bytes = canonicalize_snapshot(fixture["snapshot"], fixture["canonical_version"])
    snapshot_id = snapshot_id_from_snapshot(fixture["snapshot"], fixture["canonical_version"])

    assert canonical_bytes.decode("utf-8") == fixture["canonical_bytes"]
    assert snapshot_id == fixture["snapshot_id"]


def test_epoch_fixture_matches_expected_bytes_and_id() -> None:
    fixture = _load_fixture("v1_epoch_basic.json")
    canonical_bytes = canonicalize_epoch_header(fixture["epoch_header"], fixture["canonical_version"])
    epoch_id = epoch_id_from_header(fixture["epoch_header"], fixture["canonical_version"])

    assert canonical_bytes.decode("utf-8") == fixture["canonical_bytes"]
    assert epoch_id == fixture["epoch_id"]


def test_snapshot_key_reordering_is_canonicalized() -> None:
    fixture = _load_fixture("v1_snapshot_basic.json")
    # Reorder top-level keys inside snapshot; canonicalization should normalize.
    snapshot_variant = {
        "edges": list(fixture["snapshot"]["edges"]),
        "schema_version": fixture["snapshot"]["schema_version"],
        "nodes": list(fixture["snapshot"]["nodes"]),
    }
    canonical_bytes = canonicalize_snapshot(snapshot_variant, fixture["canonical_version"])
    assert canonical_bytes.decode("utf-8") == fixture["canonical_bytes"]


def test_sequence_order_changes_hash() -> None:
    fixture = _load_fixture("v1_snapshot_basic.json")
    swapped = dict(fixture["snapshot"])
    swapped["nodes"] = list(reversed(fixture["snapshot"]["nodes"]))
    canonical_original = canonicalize_snapshot(fixture["snapshot"], fixture["canonical_version"])
    canonical_swapped = canonicalize_snapshot(swapped, fixture["canonical_version"])

    assert canonical_original != canonical_swapped
    assert snapshot_id_from_snapshot(fixture["snapshot"]) != snapshot_id_from_snapshot(swapped)


def test_rejects_non_mapping_snapshot_payload() -> None:
    with pytest.raises(CanonicalSerializationError):
        canonicalize_snapshot(["not-a-mapping"])  # type: ignore[arg-type]


def test_rejects_nonfinite_numbers() -> None:
    snapshot = {"schema_version": "1.0", "nodes": [{"id": "n1", "value": math.nan}], "edges": []}
    with pytest.raises(CanonicalSerializationError):
        canonicalize_snapshot(snapshot)


def test_rejects_unsupported_version() -> None:
    snapshot = {"schema_version": "1.0"}
    with pytest.raises(CanonicalSerializationError):
        canonicalize_snapshot(snapshot, canonical_version="rh.canon.v0")
