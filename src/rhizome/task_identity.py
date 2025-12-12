"""Deterministic identity helpers for tasks and templates."""

from __future__ import annotations

from rhizome.identity import derive_namespace, namespace_from_url, stable_uuid

_TASK_NAMESPACE = namespace_from_url("rhizome:tasks")
TEMPLATE_NAMESPACE = derive_namespace(_TASK_NAMESPACE, "template")
INSTANCE_NAMESPACE = derive_namespace(_TASK_NAMESPACE, "instance")


def stable_template_uuid(file_id: str) -> str:
    """Derive a stable UUID for a task template from its file_id."""

    if not file_id:
        raise ValueError("template file_id is required for stable UUID derivation")
    return stable_uuid(TEMPLATE_NAMESPACE, file_id)


def stable_instance_uuid(instance_id: str) -> str:
    """Derive a stable UUID for a task instance from its id."""

    if not instance_id:
        raise ValueError("instance id is required for stable UUID derivation")
    return stable_uuid(INSTANCE_NAMESPACE, instance_id)


def validate_template_uuid(file_id: str, stable_id: str | None) -> str:
    """Ensure the provided stable UUID matches the derived value for `file_id`."""

    expected = stable_template_uuid(file_id)
    if stable_id and stable_id != expected:
        raise ValueError(f"stable_uuid mismatch for {file_id}: expected {expected}, saw {stable_id}")
    return expected
