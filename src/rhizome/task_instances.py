"""Helpers for Task Instance projections."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import List, Mapping, Optional

import yaml

from rhizome.task_templates import TemplateSection

logger = logging.getLogger(__name__)


@dataclass
class TemplateIdentity:
    file_id: Optional[str]
    human_title: Optional[str]
    stable_uuid: Optional[str]


@dataclass
class TemplateCapability:
    id: str
    name: str
    description: Optional[str]
    introduced_by: TemplateIdentity


@dataclass
class DependencyRef:
    type: str
    target: TemplateIdentity
    description: Optional[str]


@dataclass
class TemplateLifecycle:
    state: Optional[str]
    progress_count: int


@dataclass
class TemplateProjection:
    origin: Optional[str]
    path: Optional[str]


@dataclass
class TemplateSummaryMeta:
    schema_version: str
    generated_at: str


@dataclass
class Anchor:
    origin: str
    path: str
    section: Optional[str]


@dataclass
class TemplateSummary:
    identity: TemplateIdentity
    capabilities: List[TemplateCapability]
    dependencies: List[DependencyRef]
    lifecycle: TemplateLifecycle
    anchors: List[Anchor]
    projection: TemplateProjection
    meta: TemplateSummaryMeta


@dataclass
class ProgressEntry:
    ts: str
    summary: str
    percent: Optional[int]


@dataclass
class TaskInstanceStatus:
    state: Optional[str]
    progress: List[ProgressEntry]


@dataclass
class TaskInstanceMeta:
    created_at: Optional[str]
    updated_at: Optional[str]
    assigned_to: Optional[str]
    projection_origin: Optional[str]
    schema_version: str


@dataclass
class TaskInstance:
    id: str
    template_identity: TemplateIdentity
    template_summary: TemplateSummary
    instance_title: str
    sections: List[TemplateSection]
    status: TaskInstanceStatus
    anchors: List[Anchor]
    meta: TaskInstanceMeta


def load_task_instance(path: Path) -> TaskInstance:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("task instance document must be a mapping")

    instance_id = _expect_str(raw.get("id"), "id")
    template_identity = _parse_template_identity(raw.get("template_identity"), "template_identity")
    template_summary = _parse_template_summary(raw.get("template_summary"))
    instance_title = _expect_str(raw.get("instance_title"), "instance_title")
    sections = _parse_sections(raw.get("sections"))
    status = _parse_status(raw.get("status"))
    anchors = _parse_anchor_list(raw.get("anchors"), "anchors")
    meta = _parse_instance_meta(raw.get("meta"))

    return TaskInstance(
        id=instance_id,
        template_identity=template_identity,
        template_summary=template_summary,
        instance_title=instance_title,
        sections=sections,
        status=status,
        anchors=anchors,
        meta=meta,
    )


def discover_task_instances(root: Path | None = None) -> List[TaskInstance]:
    root_path = (root or Path("docs/tasks/instances")).resolve()

    if not root_path.exists():
        return []

    instances: List[TaskInstance] = []
    paths = sorted(root_path.rglob("*.yaml")) + sorted(root_path.rglob("*.yml"))
    for candidate in paths:
        if not candidate.is_file():
            continue
        try:
            instances.append(load_task_instance(candidate))
        except ValueError as exc:
            logger.debug("skipping %s: %s", candidate, exc)

    instances.sort(key=lambda entry: entry.id)
    return instances


def _parse_template_identity(raw: object, context: str) -> TemplateIdentity:
    mapping = _expect_mapping(raw, context)
    return TemplateIdentity(
        file_id=_optional_str(mapping.get("file_id"), f"{context}.file_id"),
        human_title=_optional_str(mapping.get("human_title"), f"{context}.human_title"),
        stable_uuid=_optional_str(mapping.get("stable_uuid"), f"{context}.stable_uuid"),
    )


def _parse_template_summary(raw: object) -> TemplateSummary:
    mapping = _expect_mapping(raw, "template_summary")
    identity = _parse_template_identity(mapping.get("identity"), "template_summary.identity")
    capabilities = _parse_capabilities(mapping.get("capabilities"))
    dependencies = _parse_dependencies(mapping.get("dependencies"))
    lifecycle = _parse_lifecycle(mapping.get("lifecycle"))
    anchors = _parse_anchor_list(mapping.get("anchors"), "template_summary.anchors")
    projection = _parse_projection(mapping.get("projection"))
    meta = _parse_summary_meta(mapping.get("meta"))
    return TemplateSummary(
        identity=identity,
        capabilities=capabilities,
        dependencies=dependencies,
        lifecycle=lifecycle,
        anchors=anchors,
        projection=projection,
        meta=meta,
    )


def _parse_capabilities(raw: object) -> List[TemplateCapability]:
    entries = _optional_list(raw, "template_summary.capabilities")
    capabilities: List[TemplateCapability] = []
    for idx, entry in enumerate(entries):
        context = f"template_summary.capabilities[{idx}]"
        mapping = _expect_mapping(entry, context)
        introduced_by_raw = _expect_mapping(mapping.get("introduced_by"), f"{context}.introduced_by")
        introduced_identity = _parse_template_identity(
            introduced_by_raw.get("identity"), f"{context}.introduced_by.identity"
        )
        capabilities.append(
            TemplateCapability(
                id=_expect_str(mapping.get("id"), f"{context}.id"),
                name=_expect_str(mapping.get("name"), f"{context}.name"),
                description=_optional_str(mapping.get("description"), f"{context}.description"),
                introduced_by=introduced_identity,
            )
        )
    return capabilities


def _parse_dependencies(raw: object) -> List[DependencyRef]:
    entries = _optional_list(raw, "template_summary.dependencies")
    dependencies: List[DependencyRef] = []
    for idx, entry in enumerate(entries):
        context = f"template_summary.dependencies[{idx}]"
        mapping = _expect_mapping(entry, context)
        target_raw = _expect_mapping(mapping.get("target"), f"{context}.target")
        target_identity = _parse_template_identity(target_raw.get("identity"), f"{context}.target.identity")
        dependencies.append(
            DependencyRef(
                type=_expect_str(mapping.get("type"), f"{context}.type"),
                target=target_identity,
                description=_optional_str(mapping.get("description"), f"{context}.description"),
            )
        )
    return dependencies


def _parse_lifecycle(raw: object) -> TemplateLifecycle:
    mapping = _expect_mapping(raw, "template_summary.lifecycle")
    return TemplateLifecycle(
        state=_optional_str(mapping.get("state"), "template_summary.lifecycle.state"),
        progress_count=_expect_int(mapping.get("progress_count"), "template_summary.lifecycle.progress_count"),
    )


def _parse_projection(raw: object) -> TemplateProjection:
    mapping = _expect_mapping(raw, "template_summary.projection")
    return TemplateProjection(
        origin=_optional_str(mapping.get("origin"), "template_summary.projection.origin"),
        path=_optional_str(mapping.get("path"), "template_summary.projection.path"),
    )


def _parse_summary_meta(raw: object) -> TemplateSummaryMeta:
    mapping = _expect_mapping(raw, "template_summary.meta")
    return TemplateSummaryMeta(
        schema_version=_expect_str(mapping.get("schema_version"), "template_summary.meta.schema_version"),
        generated_at=_expect_str(mapping.get("generated_at"), "template_summary.meta.generated_at"),
    )


def _parse_sections(raw: object) -> List[TemplateSection]:
    entries = _optional_list(raw, "sections")
    sections: List[TemplateSection] = []
    for idx, entry in enumerate(entries):
        context = f"sections[{idx}]"
        mapping = _expect_mapping(entry, context)
        sections.append(
            TemplateSection(
                name=_expect_str(mapping.get("name"), f"{context}.name"),
                canonical_name=_expect_str(mapping.get("canonical_name"), f"{context}.canonical_name"),
                content=_expect_str(mapping.get("content"), f"{context}.content"),
                required=_expect_bool(mapping.get("required"), f"{context}.required"),
                order=_expect_int(mapping.get("order"), f"{context}.order"),
            )
        )
    return sections


def _parse_status(raw: object) -> TaskInstanceStatus:
    mapping = _expect_mapping(raw, "status")
    progress_entries = _optional_list(mapping.get("progress"), "status.progress")
    progress = [_parse_progress(entry, idx) for idx, entry in enumerate(progress_entries)]
    return TaskInstanceStatus(
        state=_optional_str(mapping.get("state"), "status.state"),
        progress=progress,
    )


def _parse_progress(raw: object, index: int) -> ProgressEntry:
    context = f"status.progress[{index}]"
    mapping = _expect_mapping(raw, context)
    return ProgressEntry(
        ts=_expect_str(mapping.get("ts"), f"{context}.ts"),
        summary=_expect_str(mapping.get("summary"), f"{context}.summary"),
        percent=_optional_int(mapping.get("percent"), f"{context}.percent"),
    )


def _parse_anchor_list(raw: object, context: str) -> List[Anchor]:
    entries = _optional_list(raw, context)
    anchors: List[Anchor] = []
    for idx, entry in enumerate(entries):
        entry_context = f"{context}[{idx}]"
        mapping = _expect_mapping(entry, entry_context)
        anchors.append(
            Anchor(
                origin=_expect_str(mapping.get("origin"), f"{entry_context}.origin"),
                path=_expect_str(mapping.get("path"), f"{entry_context}.path"),
                section=_optional_str(mapping.get("section"), f"{entry_context}.section"),
            )
        )
    return anchors


def _parse_instance_meta(raw: object) -> TaskInstanceMeta:
    mapping = _expect_mapping(raw, "meta")
    return TaskInstanceMeta(
        created_at=_optional_str(mapping.get("created_at"), "meta.created_at"),
        updated_at=_optional_str(mapping.get("updated_at"), "meta.updated_at"),
        assigned_to=_optional_str(mapping.get("assigned_to"), "meta.assigned_to"),
        projection_origin=_optional_str(mapping.get("projection_origin"), "meta.projection_origin"),
        schema_version=_expect_str(mapping.get("schema_version"), "meta.schema_version"),
    )


def template_summary_from_mapping(raw: object) -> TemplateSummary:
    """Parse the canonical template summary mapping produced by TaskTemplate."""
    return _parse_template_summary(raw)


def _expect_mapping(raw: object, context: str) -> Mapping[str, object]:
    if not isinstance(raw, Mapping):
        raise ValueError(f"{context} must be a mapping")
    return raw


def _optional_list(raw: object, context: str) -> List[object]:
    if raw is None:
        return []
    if not isinstance(raw, list):
        raise ValueError(f"{context} must be a list")
    return raw


def _expect_str(raw: object, context: str) -> str:
    if not isinstance(raw, str):
        raise ValueError(f"{context} must be a string")
    return raw


def _optional_str(raw: object, context: str) -> Optional[str]:
    if raw is None:
        return None
    if not isinstance(raw, str):
        raise ValueError(f"{context} must be a string or null")
    return raw


def _expect_bool(raw: object, context: str) -> bool:
    if not isinstance(raw, bool):
        raise ValueError(f"{context} must be a boolean")
    return raw


def _expect_int(raw: object, context: str) -> int:
    if not isinstance(raw, int):
        raise ValueError(f"{context} must be an integer")
    return raw


def _optional_int(raw: object, context: str) -> Optional[int]:
    if raw is None:
        return None
    if not isinstance(raw, int):
        raise ValueError(f"{context} must be an integer or null")
    return raw
