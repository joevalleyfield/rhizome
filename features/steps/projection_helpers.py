from __future__ import annotations

import json
from copy import deepcopy
from typing import Any, Callable, Iterable, List


def _normalize_value(value: Any) -> Any:
    """Recursively strip UUID reference fields so bundles compare deterministically."""

    if isinstance(value, dict):
        return {
            key: _normalize_value(val)
            for key, val in value.items()
            if key not in {"id", "from", "to"}
        }
    if isinstance(value, list):
        return [_normalize_value(item) for item in value]
    return value


def strip_uuid_fields(value: Any) -> Any:
    """Recursively remove UUID-like keys before equality checks."""

    return _normalize_value(value)


def _projection_order_key(item: dict, index: int) -> tuple[int, int, int]:
    projection = item.get("metadata", {}).get("projection", {})
    order = projection.get("projection_order")
    if isinstance(order, int):
        return (0, order, index)
    return (1, index, 0)


def _sorted_and_stripped(items: list[dict]) -> list[dict]:
    normalized = [
        (_projection_order_key(item, idx), strip_uuid_fields(item))
        for idx, item in enumerate(items)
    ]
    normalized.sort(key=lambda pair: pair[0])
    return [item for _, item in normalized]


def normalize_structural_bundle(bundle: dict) -> dict:
    """Normalize a structural bundle by sorting nodes/edges and stripping UUIDs."""

    return {
        "metadata": strip_uuid_fields(bundle.get("metadata", {})),
        "nodes": _sorted_and_stripped(bundle.get("nodes", [])),
        "edges": _sorted_and_stripped(bundle.get("edges", [])),
    }


def strip_event_log_fields(event: dict, *, remove_keys: Iterable[str] | None = None) -> dict:
    """Copy an event and drop envelope fields that change each run."""

    remove = remove_keys or ("id", "ts", "prev", "hash")
    copy = deepcopy(event)
    for key in remove:
        copy.pop(key, None)
    return copy


def _default_event_sort_key(event: dict) -> tuple[str, str]:
    payload = event.get("payload", {})
    serialized_payload = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return (
        event.get("type", ""),
        serialized_payload,
    )


def normalize_event_sequence(
    events: Iterable[dict],
    *,
    sort_key: Callable[[dict], Any] | None = None,
) -> List[dict]:
    """Normalize event sequences for CLI/API comparisons."""

    normalized = [strip_event_log_fields(event) for event in events]
    key = sort_key or _default_event_sort_key
    normalized.sort(key=key)
    return normalized


def projection_order_sort_key(event: dict) -> Any:
    """Sort key helper that relies on metadata projection ordering."""

    return event["metadata"]["projection"]["projection_order"]
