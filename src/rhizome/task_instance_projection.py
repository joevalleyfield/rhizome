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


def project_task_instances(root: Path | None = None) -> List[Dict[str, object]]:
    instances = discover_task_instances(root)
    return [_instance_to_mapping(instance) for instance in instances]


def _instance_to_mapping(instance: TaskInstance) -> Dict[str, object]:
    return {
        "id": instance.id,
        "template_identity": _identity_to_mapping(instance.template_identity),
        "template_summary": _template_summary_to_mapping(instance.template_summary),
        "instance_title": instance.instance_title,
        "sections": [_section_to_mapping(section) for section in instance.sections],
        "status": _status_to_mapping(instance.status),
        "anchors": [_anchor_to_mapping(anchor) for anchor in instance.anchors],
        "meta": _meta_to_mapping(instance.meta),
    }


def _identity_to_mapping(identity: TemplateIdentity) -> Dict[str, Optional[str]]:
    return {
        "file_id": identity.file_id,
        "human_title": identity.human_title,
        "stable_uuid": identity.stable_uuid,
    }


def _template_summary_to_mapping(summary: TemplateSummary) -> Dict[str, object]:
    return {
        "identity": _identity_to_mapping(summary.identity),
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
        "introduced_by": {"identity": _identity_to_mapping(cap.introduced_by)},
    }


def _dependency_to_mapping(dep: DependencyRef) -> Dict[str, object]:
    return {
        "type": dep.type,
        "target": {"identity": _identity_to_mapping(dep.target)},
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
