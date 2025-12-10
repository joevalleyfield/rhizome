"""Canonical snapshot/epoch serialization and ID derivation.

This module implements the canonicalization contract defined in
`schema/canonical_snapshot_serialization.md` for the `rh.canon.v1` format.
It is intentionally isolated from projections/storage so hash derivation can be
validated independently.
"""

from __future__ import annotations

import json
import math
import hashlib
from typing import Any, Mapping

CANONICAL_VERSION = "rh.canon.v1"
SNAPSHOT_PREFIX = "rh:snap:"
EPOCH_PREFIX = "rh:epoch:"


class CanonicalSerializationError(ValueError):
    """Raised when inputs fail canonicalization rules."""


def _assert_finite_numbers(value: Any) -> None:
    """Recursively ensure floats are finite; reject NaN/Inf."""

    if isinstance(value, float) and not math.isfinite(value):
        raise CanonicalSerializationError("Non-finite float not allowed in canonical payload")
    if isinstance(value, Mapping):
        for item in value.values():
            _assert_finite_numbers(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            _assert_finite_numbers(item)


def _require_keys(payload: Mapping[str, Any], allowed_keys: set[str]) -> None:
    """Ensure only expected top-level keys are present."""

    unexpected = set(payload.keys()) - allowed_keys
    if unexpected:
        raise CanonicalSerializationError(f"Unexpected canonical payload keys: {sorted(unexpected)}")


def _canonical_bytes(payload: Mapping[str, Any]) -> bytes:
    """Serialize a validated payload to canonical bytes."""

    try:
        return json.dumps(payload, separators=(",", ":"), sort_keys=True, allow_nan=False).encode("utf-8")
    except ValueError as exc:
        raise CanonicalSerializationError(str(exc)) from exc


def canonicalize_snapshot(snapshot: Mapping[str, Any], canonical_version: str = CANONICAL_VERSION) -> bytes:
    """Produce canonical bytes for a semantic snapshot payload."""

    if not isinstance(snapshot, Mapping):
        raise CanonicalSerializationError("Snapshot payload must be a mapping")
    payload = {"canonical_version": canonical_version, "snapshot": snapshot}
    _require_keys(payload, {"canonical_version", "snapshot"})
    if payload["canonical_version"] != CANONICAL_VERSION:
        raise CanonicalSerializationError(
            f"Unsupported canonical_version {payload['canonical_version']}; expected {CANONICAL_VERSION}"
        )
    _assert_finite_numbers(payload)
    return _canonical_bytes(payload)


def canonicalize_epoch_header(epoch_header: Mapping[str, Any], canonical_version: str = CANONICAL_VERSION) -> bytes:
    """Produce canonical bytes for an epoch header payload."""

    if not isinstance(epoch_header, Mapping):
        raise CanonicalSerializationError("Epoch header payload must be a mapping")
    payload = {"canonical_version": canonical_version, "epoch_header": epoch_header}
    _require_keys(payload, {"canonical_version", "epoch_header"})
    if payload["canonical_version"] != CANONICAL_VERSION:
        raise CanonicalSerializationError(
            f"Unsupported canonical_version {payload['canonical_version']}; expected {CANONICAL_VERSION}"
        )
    _assert_finite_numbers(payload)
    return _canonical_bytes(payload)


def _prefixed_sha256(data: bytes, prefix: str) -> str:
    digest = hashlib.sha256(data).hexdigest()
    return f"{prefix}{digest}"


def snapshot_id_from_snapshot(snapshot: Mapping[str, Any], canonical_version: str = CANONICAL_VERSION) -> str:
    """Canonicalize a snapshot payload and derive a SnapshotId."""

    canonical_bytes = canonicalize_snapshot(snapshot, canonical_version=canonical_version)
    return _prefixed_sha256(canonical_bytes, SNAPSHOT_PREFIX)


def epoch_id_from_header(epoch_header: Mapping[str, Any], canonical_version: str = CANONICAL_VERSION) -> str:
    """Canonicalize an epoch header payload and derive an EpochId."""

    canonical_bytes = canonicalize_epoch_header(epoch_header, canonical_version=canonical_version)
    return _prefixed_sha256(canonical_bytes, EPOCH_PREFIX)


def snapshot_identity(snapshot: Mapping[str, Any], canonical_version: str = CANONICAL_VERSION) -> dict[str, Any]:
    """Return canonical bytes and SnapshotId for a snapshot payload."""

    canonical_bytes = canonicalize_snapshot(snapshot, canonical_version=canonical_version)
    return {
        "canonical_version": canonical_version,
        "snapshot_id": _prefixed_sha256(canonical_bytes, SNAPSHOT_PREFIX),
        "canonical_bytes": canonical_bytes.decode("utf-8"),
    }


def epoch_identity(epoch_header: Mapping[str, Any], canonical_version: str = CANONICAL_VERSION) -> dict[str, Any]:
    """Return canonical bytes and EpochId for an epoch header payload."""

    canonical_bytes = canonicalize_epoch_header(epoch_header, canonical_version=canonical_version)
    return {
        "canonical_version": canonical_version,
        "epoch_id": _prefixed_sha256(canonical_bytes, EPOCH_PREFIX),
        "canonical_bytes": canonical_bytes.decode("utf-8"),
    }
