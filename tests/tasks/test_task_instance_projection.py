from __future__ import annotations

from pathlib import Path
from textwrap import dedent

from rhizome.task_instances import discover_task_instances, load_task_instance
from rhizome.task_instance_projection import project_task_instances
from rhizome.task_identity import stable_template_uuid


def _write_instance(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(dedent(content).lstrip(), encoding="utf-8")


def _instance_yaml(instance_id: str, title: str) -> str:
    template_id = "docs/tasks/open/task_shape_projection.md"
    template_uuid = stable_template_uuid(template_id)
    return f"""
id: "{instance_id}"
template_identity:
  file_id: "{template_id}"
  human_title: "Task Shape Projection"
  stable_uuid: "{template_uuid}"
template_summary:
  identity:
    file_id: "{template_id}"
    human_title: "Task Shape Projection"
    stable_uuid: "{template_uuid}"
  capabilities:
    - id: "cap:task-grammar"
      name: "Task Shape Grammar"
      description: "Defines required sections for templates."
      introduced_by:
        identity:
          file_id: "{template_id}"
          human_title: "Task Shape Projection"
          stable_uuid: "{template_uuid}"
  dependencies:
    - type: depends_on
      target:
        identity:
          file_id: "{template_id}"
          human_title: "Task Shape Projection"
          stable_uuid: "{template_uuid}"
  lifecycle:
    state: "draft"
    progress_count: 0
  anchors:
    - origin: "markdown"
      path: "{template_id}"
      section: "Goal"
  projection:
    origin: "markdown"
    path: "{template_id}"
  meta:
    schema_version: "task_template:v0"
    generated_at: "2025-11-18T00:00:00Z"
instance_title: "{title}"
sections:
  - name: "Goal"
    canonical_name: "goal"
    content: "Define the grammar."
    required: true
    order: 1
status:
  state: "in-progress"
  progress:
    - ts: "2025-11-18T12:00:00Z"
      summary: "Initial draft."
      percent: 10
anchors:
  - origin: "notebook"
    path: "notebooks/task-shapes.ipynb[cells/4]"
    section: "Goal"
meta:
  created_at: "2025-11-18T12:00:00Z"
  updated_at: "2025-11-18T12:30:00Z"
  assigned_to: "user:tim"
  projection_origin: "notebook"
  schema_version: "task_instance:v0"
"""


def test_load_task_instance_parses_template_summary(tmp_path: Path) -> None:
    instance_path = tmp_path / "draft.yaml"
    _write_instance(instance_path, _instance_yaml("instance:task-shape-draft", "Draft Task Shape Grammar"))

    instance = load_task_instance(instance_path)

    assert instance.id == "instance:task-shape-draft"
    assert instance.instance_title == "Draft Task Shape Grammar"
    assert instance.template_identity.file_id == "docs/tasks/open/task_shape_projection.md"
    assert instance.template_summary.identity.human_title == "Task Shape Projection"
    assert instance.template_summary.capabilities[0].name == "Task Shape Grammar"
    assert instance.template_summary.dependencies[0].type == "depends_on"
    assert instance.status.state == "in-progress"
    assert instance.status.progress[0].percent == 10
    assert instance.meta.assigned_to == "user:tim"


def test_discover_task_instances_sorts_results(tmp_path: Path) -> None:
    base = tmp_path / "instances"
    _write_instance(base / "beta.yaml", _instance_yaml("instance:beta", "Beta Task"))
    _write_instance(base / "alpha.yaml", _instance_yaml("instance:alpha", "Alpha Task"))

    instances = discover_task_instances(base)

    assert [instance.id for instance in instances] == ["instance:alpha", "instance:beta"]


def test_project_task_instances_serializes_schema(tmp_path: Path) -> None:
    base = tmp_path / "instances"
    _write_instance(base / "one.yaml", _instance_yaml("instance:one", "One Task"))

    snapshots = project_task_instances(base)

    assert len(snapshots) == 1
    output = snapshots[0]
    assert output["id"] == "instance:one"
    assert output["instance_title"] == "One Task"
    assert output["template_summary"]["identity"]["file_id"] == "docs/tasks/open/task_shape_projection.md"
    assert output["template_summary"]["capabilities"][0]["name"] == "Task Shape Grammar"
    assert output["status"]["progress"][0]["percent"] == 10
