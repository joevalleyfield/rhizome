from __future__ import annotations

from pathlib import Path
import json
from textwrap import dedent

from rhizome.tools.task_graph import build_task_graph
from rhizome.task_identity import stable_template_uuid


def _write_template(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        dedent(
            """
            # Task: Graph Task

            - Category: Collaboration
            - Enables:
              - graph navigation
            - Depends on:
              - docs/tasks/open/task_shape_projection.md

            ## Goal
            Provide a deterministic task graph projection.

            ## Deliverables
            - Emit graph nodes and edges.

            ## Exit Criteria
            Graph projection is consumable.
            """
        ).lstrip(),
        encoding="utf-8",
    )


def _instance_yaml(template_id: str, title: str) -> str:
    template_uuid = stable_template_uuid(template_id)
    return f"""
id: "instance:graph-draft"
template_identity:
  file_id: "{template_id}"
  human_title: "Graph Task"
  stable_uuid: "{template_uuid}"
template_summary:
  identity:
    file_id: "{template_id}"
    human_title: "Graph Task"
    stable_uuid: "{template_uuid}"
  capabilities:
    - id: "cap:graph-navigation"
      name: "graph navigation"
      description: "Graph navigation capability."
      introduced_by:
        identity:
          file_id: "{template_id}"
          human_title: "Graph Task"
          stable_uuid: "{template_uuid}"
  dependencies:
    - type: depends_on
      target:
        identity:
          file_id: "{template_id}"
          human_title: "Graph Task"
          stable_uuid: "{template_uuid}"
      description: "Depends on the same template."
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
    generated_at: "2025-12-06T12:00:00Z"
instance_title: "{title}"
sections:
  - name: "Goal"
    canonical_name: "goal"
    content: "Capture graph progress."
    required: true
    order: 1
status:
  state: "in-progress"
  progress:
    - ts: "2025-12-06T12:00:00Z"
      summary: "Started graph work."
      percent: 10
anchors:
  - origin: "notebook"
    path: "notebooks/task-graph.ipynb[cells/2]"
    section: "Goal"
meta:
  created_at: "2025-12-06T12:00:00Z"
  updated_at: "2025-12-06T12:30:00Z"
  assigned_to: "user:tim"
  projection_origin: "notebook"
  schema_version: "task_instance:v0"
"""


def test_build_task_graph_includes_nodes_and_edges(tmp_path: Path) -> None:
    templates_root = tmp_path / "docs/tasks/templates"
    _write_template(templates_root / "open/graph-task.md")
    tasks_root = tmp_path / "docs/tasks"
    _write_template(tasks_root / "open/graph-task.md")

    graph = build_task_graph(
        templates_root=templates_root,
        tasks_root=tasks_root,
        include_tasks_as_templates=True,
        repo_root=tmp_path,
        generated_at="2025-12-06T12:00:00Z",
        projection_origin="markdown",
        provenance_source="cli",
        provenance_commit="abc123",
    )

    nodes = {node["id"]: node for node in graph["nodes"]}
    assert "docs/tasks/open/graph-task.md" in nodes
    assert nodes["docs/tasks/open/graph-task.md"]["template_summary"]["identity"]["human_title"] == "Task: Graph Task"
    assert nodes["cap:graph-navigation"]["kind"] == "capability"
    instance_id = "instance:docs-tasks-open-graph-task.md"
    assert nodes[instance_id]["kind"] == "instance"

    edge_types = {edge["type"] for edge in graph["edges"]}
    assert {"enables", "depends_on", "instantiates"}.issubset(edge_types)
    assert graph["schema_version"] == "task_graph:v0"
    assert graph["generated_at"] == "2025-12-06T12:00:00Z"
    assert graph["provenance"]["source"] == "cli"
    assert graph["provenance"]["commit"] == "abc123"


def test_build_task_graph_treats_tasks_as_instances_by_default(tmp_path: Path) -> None:
    tasks_root = tmp_path / "docs/tasks"
    _write_template(tasks_root / "open/graph-task.md")

    graph = build_task_graph(
        templates_root=tmp_path / "docs/tasks/templates",  # empty
        tasks_root=tasks_root,
        repo_root=tmp_path,
        generated_at="2025-12-06T12:00:00Z",
        projection_origin="markdown",
        provenance_source="cli",
        provenance_commit="abc123",
    )

    nodes = {node["id"]: node for node in graph["nodes"]}
    assert any(node["kind"] == "instance" for node in nodes.values())
    assert any(edge["type"] == "instantiates" for edge in graph["edges"])


def test_build_task_graph_accepts_template_catalog(tmp_path: Path) -> None:
    catalog_path = tmp_path / "templates.json"
    catalog_uuid = stable_template_uuid("docs/tasks/open/catalog-task.md")
    catalog_path.write_text(
        json.dumps(
            {
                "schema_version": "task_template_catalog:v0",
                "templates": [
                    {
                        "identity": {
                            "file_id": "docs/tasks/open/catalog-task.md",
                            "human_title": "Catalog Task",
                            "stable_uuid": catalog_uuid,
                        },
                        "capabilities": [
                            {
                                "id": "cap:catalog",
                                "name": "catalog cap",
                                "description": None,
                                "introduced_by": {
                                    "identity": {
                                        "file_id": "docs/tasks/open/catalog-task.md",
                                        "human_title": "Catalog Task",
                                        "stable_uuid": catalog_uuid,
                                    }
                                },
                            }
                        ],
                        "dependencies": [],
                        "lifecycle": {"state": "draft", "progress_count": 0},
                        "anchors": [{"origin": "markdown", "path": "docs/tasks/open/catalog-task.md", "section": None}],
                        "projection": {"origin": "markdown", "path": "docs/tasks/open/catalog-task.md"},
                        "meta": {"schema_version": "task_template:v0", "generated_at": "2025-12-06T12:00:00Z"},
                    }
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    graph = build_task_graph(
        templates_catalog=catalog_path,
        tasks_root=tmp_path / "docs/tasks",  # empty
        repo_root=tmp_path,
        generated_at="2025-12-06T12:00:00Z",
        projection_origin="markdown",
        provenance_source="cli",
        provenance_commit="abc123",
    )

    nodes = {node["id"]: node for node in graph["nodes"]}
    assert "docs/tasks/open/catalog-task.md" in nodes
    assert nodes["docs/tasks/open/catalog-task.md"]["kind"] == "template"
    assert "cap:catalog" in nodes
