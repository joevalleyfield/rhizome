from __future__ import annotations

from pathlib import Path
from textwrap import dedent

from rhizome.tools.task_graph import build_task_graph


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
    return f"""
id: "instance:graph-draft"
template_identity:
  file_id: "{template_id}"
  human_title: "Graph Task"
  stable_uuid: null
template_summary:
  identity:
    file_id: "{template_id}"
    human_title: "Graph Task"
    stable_uuid: null
  capabilities:
    - id: "cap:graph-navigation"
      name: "graph navigation"
      description: "Graph navigation capability."
      introduced_by:
        identity:
          file_id: "{template_id}"
          human_title: "Graph Task"
          stable_uuid: null
  dependencies:
    - type: depends_on
      target:
        identity:
          file_id: "{template_id}"
          human_title: "Graph Task"
          stable_uuid: null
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
    templates_root = tmp_path / "docs/tasks"
    _write_template(templates_root / "open/graph-task.md")
    instances_root = tmp_path / "docs/tasks/instances"
    instances_root.mkdir(parents=True, exist_ok=True)
    (instances_root / "graph-instance.yaml").write_text(
        dedent(_instance_yaml("docs/tasks/open/graph-task.md", "Graph Draft")).lstrip(),
        encoding="utf-8",
    )

    graph = build_task_graph(
        templates_root=templates_root,
        instances_root=instances_root,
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
    assert nodes["instance:graph-draft"]["kind"] == "instance"

    edge_types = {edge["type"] for edge in graph["edges"]}
    assert {"enables", "depends_on", "instantiates"}.issubset(edge_types)
    assert graph["schema_version"] == "task_graph:v0"
    assert graph["generated_at"] == "2025-12-06T12:00:00Z"
    assert graph["provenance"]["source"] == "cli"
    assert graph["provenance"]["commit"] == "abc123"
