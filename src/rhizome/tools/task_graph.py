"""CLI for generating the Task Graph projection artifact."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

from rhizome.task_graph_projection import project_task_graph
from rhizome.task_instances import (
    TaskInstance,
    TaskInstanceMeta,
    TaskInstanceStatus,
    TemplateSummary,
    TemplateIdentity,
    discover_task_instances,
    template_summary_from_mapping,
)
from rhizome.task_templates import TaskTemplate, discover_task_templates
from rhizome.task_identity import stable_template_uuid


def _current_timestamp() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _git_commit() -> str | None:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.SubprocessError:
        return None
    return result.stdout.strip() or None


def build_task_graph(
    *,
    templates_root: Path | None = None,
    templates_catalog: Path | None = None,
    tasks_root: Path | None = None,
    tasks_catalog: Path | None = None,
    include_tasks_as_templates: bool = False,
    derive_tasks_as_instances: bool = True,
    repo_root: Path | None = None,
    generated_at: Optional[str] = None,
    projection_origin: str = "markdown",
    provenance_source: str = "local:cli",
    provenance_commit: Optional[str] = None,
) -> Dict[str, object]:
    template_root = (templates_root or Path("docs/tasks/templates")).resolve()
    repo_root_path = (repo_root or Path(".")).resolve()
    tasks_root_path = (tasks_root or Path("docs/tasks")).resolve()
    timestamp = generated_at or _current_timestamp()
    summaries = _load_template_summaries(
        template_root,
        repo_root_path,
        timestamp,
        projection_origin,
        templates_catalog,
    )
    instances: List[TaskInstance] = []
    instances.extend(discover_task_instances(tasks_root_path))
    if derive_tasks_as_instances:
        instances.extend(
            _templates_to_instances(
                discover_task_templates(root=tasks_root_path, repo_root=repo_root_path),
                generated_at=timestamp,
                projection_origin=projection_origin,
            )
        )
    if tasks_catalog:
        instances.extend(_load_tasks_catalog(tasks_catalog))
    if include_tasks_as_templates:
        summaries.extend(
            _load_template_summaries(
                tasks_root_path,
                repo_root_path,
                timestamp,
                projection_origin,
                None,
            )
        )
    return project_task_graph(
        template_summaries=summaries,
        instances=instances,
        generated_at=timestamp,
        provenance_source=provenance_source,
        provenance_commit=provenance_commit,
    )


def _load_template_summaries(
    root: Path,
    repo_root: Path,
    generated_at: str,
    projection_origin: str,
    catalog: Path | None,
) -> List[TemplateSummary]:
    if catalog:
        return _load_template_catalog(catalog)
    templates = sorted(discover_task_templates(root=root, repo_root=repo_root), key=lambda template: template.id)
    summaries: List[object] = []
    for template in templates:
        raw_summary = template.to_summary(generated_at=generated_at, projection_origin=projection_origin)
        summaries.append(template_summary_from_mapping(raw_summary))
    return summaries


def _load_template_catalog(path: Path) -> List[TemplateSummary]:
    data = json.loads(path.read_text(encoding="utf-8"))
    entries = []
    if isinstance(data, dict) and isinstance(data.get("templates"), list):
        entries = data["templates"]
    elif isinstance(data, list):
        entries = data
    summaries: List[TemplateSummary] = []
    for entry in entries:
        if isinstance(entry, dict):
            summaries.append(template_summary_from_mapping(entry))
    return summaries


def _load_tasks_catalog(path: Path) -> List[TaskInstance]:
    data = json.loads(path.read_text(encoding="utf-8"))
    entries = []
    if isinstance(data, dict):
        if isinstance(data.get("tasks"), list):
            entries = data["tasks"]
        elif isinstance(data.get("instances"), list):
            entries = data["instances"]
    elif isinstance(data, list):
        entries = data
    instances: List[TaskInstance] = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        try:
            instances.append(_instance_from_mapping(entry))
        except ValueError:
            continue
    return instances


def _instance_from_mapping(raw: Dict[str, object]) -> TaskInstance:
    from rhizome.task_instances import _parse_template_identity, _parse_template_summary, _parse_sections, _parse_status, _parse_anchor_list, _parse_instance_meta

    instance_id = raw.get("id")
    if not isinstance(instance_id, str):
        raise ValueError("instance id must be a string")
    template_identity = _parse_template_identity(raw.get("template_identity"), "template_identity")
    template_summary = _parse_template_summary(raw.get("template_summary"))
    instance_title = raw.get("instance_title")
    if not isinstance(instance_title, str):
        raise ValueError("instance_title must be a string")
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


def _templates_to_instances(
    templates: List[TaskTemplate],
    *,
    generated_at: str,
    projection_origin: str,
) -> List[TaskInstance]:
    instances: List[TaskInstance] = []
    for template in templates:
        # Skip authored templates/skeletons and instance folders.
        if "/templates/" in template.id or template.id.startswith("docs/tasks/templates"):
            continue
        if "/instances/" in template.id:
            continue
        identity = TemplateIdentity(
            file_id=template.id,
            human_title=template.title,
            stable_uuid=stable_template_uuid(template.id),
        )
        summary = template_summary_from_mapping(
            template.to_summary(generated_at=generated_at, projection_origin=projection_origin)
        )
        instance_id = f"instance:{template.id.replace('/', '-').replace(':', '-')}"
        status = TaskInstanceStatus(state=template.status, progress=[])
        anchors = [{"origin": "markdown", "path": template.id, "section": None}]
        meta = TaskInstanceMeta(
            created_at=None,
            updated_at=None,
            assigned_to=None,
            projection_origin=projection_origin,
            schema_version="task_instance:v0",
        )
        instances.append(
            TaskInstance(
                id=instance_id,
                template_identity=identity,
                template_summary=summary,
                instance_title=template.title,
                sections=template.sections,
                status=status,
                anchors=anchors,
                meta=meta,
            )
        )
    return instances


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Serialize the Task Graph projection")
    parser.add_argument("--templates-root", type=Path, default=Path("docs/tasks/templates"), help="Root containing task templates (authored skeletons by default)")
    parser.add_argument("--templates-catalog", type=Path, help="Template catalog JSON to use instead of sweeping a templates root")
    parser.add_argument("--tasks-root", type=Path, default=Path("docs/tasks"), help="Root containing project tasks; treated as instances by default")
    parser.add_argument("--tasks-catalog", type=Path, help="Catalog of tasks-as-instances (JSON/YAML) to ingest")
    parser.add_argument("--include-tasks-as-templates", action="store_true", help="Also treat tasks as templates (opt-in)")
    parser.add_argument(
        "--no-derive-tasks-as-instances",
        dest="derive_tasks_as_instances",
        action="store_false",
        help="Do not derive instances from Markdown tasks; use only task instance YAML/catalog inputs.",
    )
    parser.add_argument("--repo-root", type=Path, default=Path("."), help="Repository root for computing template ids")
    parser.add_argument("--generated-at", help="ISO 8601 timestamp used for graph generation metadata")
    parser.add_argument(
        "--projection-origin",
        default="markdown",
        help="Canonical projection origin string to record with template summaries",
    )
    parser.add_argument("--provenance-source", default="local:cli", help="Label describing the projection source")
    parser.add_argument("--provenance-commit", help="Optional git commit hash to record in provenance")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("artifacts/task-graph.json"),
        help="Write the graph artifact to a file instead of stdout",
    )

    args = parser.parse_args(argv)
    generated_at = args.generated_at or _current_timestamp()
    safe_commit = args.provenance_commit or _git_commit()
    graph = build_task_graph(
        templates_root=args.templates_root,
        templates_catalog=args.templates_catalog,
        tasks_root=args.tasks_root,
        tasks_catalog=args.tasks_catalog,
        include_tasks_as_templates=args.include_tasks_as_templates,
        derive_tasks_as_instances=args.derive_tasks_as_instances,
        repo_root=args.repo_root,
        generated_at=generated_at,
        projection_origin=args.projection_origin,
        provenance_source=args.provenance_source,
        provenance_commit=safe_commit,
    )

    payload = json.dumps(graph, indent=2, ensure_ascii=False)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(payload, encoding="utf-8")
    else:
        sys.stdout.write(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
