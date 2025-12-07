from __future__ import annotations

from pathlib import Path
from textwrap import dedent

import yaml

from rhizome.task_instance_generator import build_task_instance, generate_task_instances
from rhizome.task_templates import TaskTemplate, TemplateSection


def _sample_template() -> TaskTemplate:
    return TaskTemplate(
        id="docs/tasks/open/sample-task.md",
        title="Sample Task",
        path=Path("docs/tasks/open/sample-task.md"),
        metadata={
            "Category": "Testing",
            "Enables": ["demo capability"],
            "Depends on": ["docs/tasks/open/task_shape_projection.md"],
        },
        sections=[
            TemplateSection(
                name="Goal",
                canonical_name="goal",
                content="Validate the generator.",
                required=True,
                order=1,
            )
        ],
        status="Draft",
    )


def _write_template(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        dedent(
            """
            # Task: Sample Task

            - Category: Testing
            - Enables:
              - demo capability
            - Depends on:
              - docs/tasks/open/task_shape_projection.md

            ## Goal
            Validate the generator.
            """
        ).lstrip(),
        encoding="utf-8",
    )


def test_build_task_instance_carries_template_summary() -> None:
    template = _sample_template()
    instance = build_task_instance(
        template,
        generated_at="2025-12-07T00:00:00Z",
        assigned_to="user:tim",
        projection_origin="markdown",
    )

    assert instance.id.startswith("instance:docs-tasks-open-sample-task-md")
    assert instance.meta.schema_version == "task_instance:v0"
    assert instance.meta.assigned_to == "user:tim"
    assert instance.template_summary.capabilities[0].name == "demo capability"
    assert instance.template_summary.dependencies[0].type == "depends_on"


def test_generate_task_instances_writes_files(tmp_path: Path) -> None:
    templates_root = tmp_path / "docs/tasks"
    template_path = templates_root / "open/sample-task.md"
    _write_template(template_path)
    instances_root = tmp_path / "docs/tasks/instances"

    generate_task_instances(
        templates_root=templates_root,
        instances_root=instances_root,
        repo_root=tmp_path,
        generated_at="2025-12-07T00:00:00Z",
        projection_origin="markdown",
        assigned_to="user:tim",
    )

    files = list(instances_root.glob("instance_*.yaml"))
    assert len(files) == 1
    payload = yaml.safe_load(files[0].read_text(encoding="utf-8"))
    assert payload["template_summary"]["identity"]["file_id"] == "docs/tasks/open/sample-task.md"
    assert payload["meta"]["assigned_to"] == "user:tim"
