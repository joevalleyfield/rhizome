"""Transforms TaskInstance dataclasses back into canonical mappings."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

from rhizome.task_instances import (
    Anchor,
    DependencyRef,
    ProgressEntry,
    TemplateCapability,
    TemplateIdentity,
    TemplateLifecycle,
    TemplateProjection,
    TemplateSummary,
    TemplateSummaryMeta,
    TaskInstance,
    TaskInstanceMeta,
    TaskInstanceStatus,
    discover_task_instances,
)
from rhizome.task_identity import validate_template_uuid


def project_task_instances(root: Path | None = None) -> List[Dict[str, object]]:
    instances = discover_task_instances(root)
    return [instance_to_mapping(instance) for instance in instances]


def instance_to_mapping(instance: TaskInstance) -> Dict[str, object]:
    _validate_instance_identity(instance)
    return {
        "id": instance.id,
        "template_identity": identity_to_mapping(instance.template_identity),
        "template_summary": template_summary_to_mapping(instance.template_summary),
        "instance_title": instance.instance_title,
        "sections": [_section_to_mapping(section) for section in instance.sections],
        "status": _status_to_mapping(instance.status),
        "anchors": [_anchor_to_mapping(anchor) for anchor in instance.anchors],
        "meta": _meta_to_mapping(instance.meta),
    }


def identity_to_mapping(identity: TemplateIdentity) -> Dict[str, Optional[str]]:
    if not identity.file_id:
        raise ValueError("template identity missing file_id; cannot serialize instance")
    expected = validate_template_uuid(identity.file_id, identity.stable_uuid)
    if not identity.stable_uuid:
        raise ValueError(f"template identity {identity.file_id} missing stable_uuid (expected {expected})")
    return {
        "file_id": identity.file_id,
        "human_title": identity.human_title,
        "stable_uuid": identity.stable_uuid,
    }


def template_summary_to_mapping(summary: TemplateSummary) -> Dict[str, object]:
    return {
        "identity": identity_to_mapping(summary.identity),
        "capabilities": [_capability_to_mapping(cap) for cap in summary.capabilities],
        "dependencies": [_dependency_to_mapping(dep) for dep in summary.dependencies],
        "lifecycle": _lifecycle_to_mapping(summary.lifecycle),
        "anchors": [_anchor_to_mapping(anchor) for anchor in summary.anchors],
        "projection": _projection_to_mapping(summary.projection),
        "meta": _summary_meta_to_mapping(summary.meta),
    }


def _capability_to_mapping(cap: TemplateCapability) -> Dict[str, object]:
    return {
        "id": cap.id,
        "name": cap.name,
        "description": cap.description,
        "introduced_by": {"identity": identity_to_mapping(cap.introduced_by)},
    }


def _dependency_to_mapping(dep: DependencyRef) -> Dict[str, object]:
    return {
        "type": dep.type,
        "target": {"identity": identity_to_mapping(dep.target)},
        "description": dep.description,
    }


def _lifecycle_to_mapping(lifecycle: TemplateLifecycle) -> Dict[str, object]:
    return {
        "state": lifecycle.state,
        "progress_count": lifecycle.progress_count,
    }


def _projection_to_mapping(projection: TemplateProjection) -> Dict[str, Optional[str]]:
    return {
        "origin": projection.origin,
        "path": projection.path,
    }


def _summary_meta_to_mapping(meta: TemplateSummaryMeta) -> Dict[str, str]:
    return {
        "schema_version": meta.schema_version,
        "generated_at": meta.generated_at,
    }


def _section_to_mapping(section: object) -> Dict[str, object]:
    return {
        "name": getattr(section, "name"),
        "canonical_name": getattr(section, "canonical_name"),
        "content": getattr(section, "content"),
        "required": getattr(section, "required"),
        "order": getattr(section, "order"),
    }


def _status_to_mapping(status: TaskInstanceStatus) -> Dict[str, object]:
    return {
        "state": status.state,
        "progress": [_progress_to_mapping(entry) for entry in status.progress],
    }


def _progress_to_mapping(entry: ProgressEntry) -> Dict[str, object]:
    return {
        "ts": entry.ts,
        "summary": entry.summary,
        "percent": entry.percent,
    }


def _anchor_to_mapping(anchor: Anchor) -> Dict[str, Optional[str]]:
    return {
        "origin": anchor.origin,
        "path": anchor.path,
        "section": anchor.section,
    }


def _meta_to_mapping(meta: TaskInstanceMeta) -> Dict[str, Optional[str]]:
    return {
        "created_at": meta.created_at,
        "updated_at": meta.updated_at,
        "assigned_to": meta.assigned_to,
        "projection_origin": meta.projection_origin,
        "schema_version": meta.schema_version,
    }


def _validate_instance_identity(instance: TaskInstance) -> None:
    if not instance.template_identity.file_id:
        raise ValueError(f"task instance {instance.id} missing template file_id")
    expected = validate_template_uuid(instance.template_identity.file_id, instance.template_identity.stable_uuid)
    if not instance.template_identity.stable_uuid:
        raise ValueError(
            f"task instance {instance.id} missing template stable_uuid (expected {expected} for {instance.template_identity.file_id})"
        )
    summary_identity = instance.template_summary.identity
    validate_template_uuid(summary_identity.file_id or instance.template_identity.file_id, summary_identity.stable_uuid)
    if summary_identity.stable_uuid != instance.template_identity.stable_uuid:
        raise ValueError(
            f"task instance {instance.id} template_identity stable_uuid mismatch: "
            f"{instance.template_identity.stable_uuid} vs {summary_identity.stable_uuid}"
        )
