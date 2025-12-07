"""Helpers for instantiating TaskTemplates as TaskInstance records."""

from __future__ import annotations

import argparse
import yaml
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, List, Optional

from rhizome.task_instance_projection import instance_to_mapping
from rhizome.task_instances import (
    TaskInstance,
    TaskInstanceMeta,
    TaskInstanceStatus,
    TemplateSummary,
    template_summary_from_mapping,
)
from rhizome.task_templates import TaskTemplate, discover_task_templates


def _slugify(text: str) -> str:
    slug = "".join(ch if ch.isalnum() or ch == "-" else "-" for ch in text.strip().lower())
    return "-".join(part for part in slug.split("-") if part)


def _instance_id_from_template(template: TaskTemplate) -> str:
    candidate = _slugify(template.id)
    return f"instance:{candidate}" if candidate else f"instance:{template.id}"


def _current_timestamp() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def build_task_instance(
    template: TaskTemplate,
    *,
    generated_at: str,
    projection_origin: str = "markdown",
    assigned_to: Optional[str] = None,
    instance_id: Optional[str] = None,
) -> TaskInstance:
    summary = template_summary_from_mapping(
        template.to_summary(generated_at=generated_at, projection_origin=projection_origin)
    )
    meta = TaskInstanceMeta(
        created_at=generated_at,
        updated_at=generated_at,
        assigned_to=assigned_to,
        projection_origin=projection_origin,
        schema_version="task_instance:v0",
    )
    status = TaskInstanceStatus(state="draft", progress=[])
    return TaskInstance(
        id=instance_id or _instance_id_from_template(template),
        template_identity=summary.identity,
        template_summary=summary,
        instance_title=template.title,
        sections=list(template.sections),
        status=status,
        anchors=list(summary.anchors),
        meta=meta,
    )


def generate_task_instances(
    *,
    templates_root: Path | None = None,
    instances_root: Path | None = None,
    repo_root: Path | None = None,
    generated_at: Optional[str] = None,
    projection_origin: str = "markdown",
    assigned_to: Optional[str] = None,
) -> List[TaskInstance]:
    template_root = (templates_root or Path("docs/tasks")).resolve()
    instances_dir = (instances_root or Path("docs/tasks/instances")).resolve()
    repo_path = (repo_root or Path(".")).resolve()
    timestamp = generated_at or _current_timestamp()

    instances_dir.mkdir(parents=True, exist_ok=True)
    templates = sorted(
        discover_task_templates(root=template_root, repo_root=repo_path), key=lambda template: template.id
    )
    created: List[TaskInstance] = []
    for template in templates:
        instance = build_task_instance(
            template,
            generated_at=timestamp,
            projection_origin=projection_origin,
            assigned_to=assigned_to,
        )
        path = instances_dir / f"{instance.id.replace(':', '_')}.yaml"
        path.write_text(
            yaml.safe_dump(instance_to_mapping(instance), sort_keys=False, allow_unicode=True),
            encoding="utf-8",
        )
        created.append(instance)
    return created


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate TaskInstance records from templates")
    parser.add_argument("--templates-root", type=Path, default=Path("docs/tasks"), help="Root containing task templates")
    parser.add_argument("--instances-root", type=Path, default=Path("docs/tasks/instances"), help="Output directory for instances")
    parser.add_argument("--repo-root", type=Path, default=Path("."), help="Repository root used to compute template IDs")
    parser.add_argument("--generated-at", help="ISO 8601 timestamp to record on metadata")
    parser.add_argument("--assigned-to", help="Assignee recorded in instance metadata")
    parser.add_argument("--projection-origin", default="markdown", help="Projection origin recorded with the template summary")

    args = parser.parse_args(argv)
    timestamp = args.generated_at or _current_timestamp()
    generate_task_instances(
        templates_root=args.templates_root,
        instances_root=args.instances_root,
        repo_root=args.repo_root,
        generated_at=timestamp,
        projection_origin=args.projection_origin,
        assigned_to=args.assigned_to,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
