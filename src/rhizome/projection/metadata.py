"""Shared projection metadata validation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Tuple


@dataclass
class ProjectionValidationError:
    """Structured validation issue for projection metadata."""

    path: str
    message: str


@dataclass
class ProjectionValidationResult:
    """Normalized projection metadata alongside any validation errors."""

    value: Dict[str, object]
    errors: List[ProjectionValidationError]

    @property
    def ok(self) -> bool:
        return not self.errors


def _validate(
    raw: Dict[str, object],
    *,
    context: str,
    canonical_origin_key: str,
    alias_keys: Iterable[str],
    default_keys: Iterable[str] = (),
) -> ProjectionValidationResult:
    allowed_keys = (
        set(default_keys)
        | {
            canonical_origin_key,
            *alias_keys,
            "path",
            "anchor",
            "slug",
            "uuid",
            "sheet",
            "cell_path",
            "thread",
            "order",
            "projection_type",
            "projection_order",
            "projection_id",
        }
    )
    cleaned: Dict[str, object] = {key: None for key in default_keys}
    errors: List[ProjectionValidationError] = []

    # Normalize origin/source.
    origin_val = raw.get(canonical_origin_key)
    if origin_val is None:
        for alias in alias_keys:
            if raw.get(alias) is not None:
                origin_val = raw.get(alias)
                break
    if origin_val is None:
        errors.append(ProjectionValidationError(path=f"{context}.{canonical_origin_key}", message="missing projection origin/source"))
    elif not isinstance(origin_val, str) or not origin_val.strip():
        errors.append(ProjectionValidationError(path=f"{context}.{canonical_origin_key}", message="origin/source must be a non-empty string"))
    else:
        cleaned[canonical_origin_key] = origin_val

    # Optional string fields.
    for key in ("path", "anchor", "slug", "uuid", "sheet", "cell_path", "thread"):
        if key not in raw:
            continue
        val = raw.get(key)
        if val is None:
            cleaned[key] = None
            continue
        if not isinstance(val, str) or (isinstance(val, str) and not val.strip()):
            errors.append(ProjectionValidationError(path=f"{context}.{key}", message="must be a non-empty string when provided"))
            continue
        cleaned[key] = val

    # Optional order payload.
    if "order" in raw:
        order_raw = raw.get("order")
        if order_raw is None:
            cleaned["order"] = None
        elif not isinstance(order_raw, dict):
            errors.append(ProjectionValidationError(path=f"{context}.order", message="must be a mapping when provided"))
        else:
            position = order_raw.get("position")
            key_val = order_raw.get("key")
            order_cleaned: Dict[str, object] = {}
            if position is not None:
                if not isinstance(position, int):
                    errors.append(ProjectionValidationError(path=f"{context}.order.position", message="must be an integer when provided"))
                else:
                    order_cleaned["position"] = position
            if key_val is not None:
                if not isinstance(key_val, str) or not key_val.strip():
                    errors.append(ProjectionValidationError(path=f"{context}.order.key", message="must be a non-empty string when provided"))
                else:
                    order_cleaned["key"] = key_val
            if order_cleaned:
                cleaned["order"] = order_cleaned

    # Unknown field detection.
    unknown = set(raw.keys()) - allowed_keys
    for key in sorted(unknown):
        errors.append(ProjectionValidationError(path=f"{context}.{key}", message="unknown projection metadata field"))

    return ProjectionValidationResult(value=cleaned, errors=errors)


def validate_projection_hints(raw: Dict[str, object]) -> ProjectionValidationResult:
    """Validate node/meta projection_hints payloads (canonical key: source)."""

    return _validate(
        raw,
        context="projection_hints",
        canonical_origin_key="source",
        alias_keys=("origin",),
        default_keys=("source", "path", "anchor", "slug", "uuid"),
    )


def validate_projection_metadata(raw: Dict[str, object], *, canonical_origin_key: str = "source") -> ProjectionValidationResult:
    """Validate projection metadata on edges/events."""

    alias_keys: Tuple[str, ...] = ("origin",) if canonical_origin_key == "source" else ("source",)
    return _validate(
        raw,
        context="projection",
        canonical_origin_key=canonical_origin_key,
        alias_keys=alias_keys,
    )
