from __future__ import annotations

from datetime import datetime, timezone
from typing import List

from rhizome.canonical_snapshot import canonicalize_epoch_header, canonicalize_snapshot, epoch_id_from_header, snapshot_id_from_snapshot
from rhizome.task_graph_projection import project_task_graph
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
)
from rhizome.task_identity import stable_template_uuid
from rhizome.task_templates import TemplateSection


def _make_template_summary() -> TemplateSummary:
    template_id = "docs/tasks/open/task_shape_projection.md"
    template_uuid = stable_template_uuid(template_id)
    identity = TemplateIdentity(
        file_id=template_id,
        human_title="Task Shape Projection",
        stable_uuid=template_uuid,
    )
    capability = TemplateCapability(
        id="cap:task-grammar",
        name="Task Shape Grammar",
        description="Defines required sections for templates.",
        introduced_by=identity,
    )
    dependency = DependencyRef(
        type="depends_on",
        target=identity,
        description="Depends on the root template.",
    )
    lifecycle = TemplateLifecycle(state="draft", progress_count=0)
    projection = TemplateProjection(origin="markdown", path=template_id)
    summary_meta = TemplateSummaryMeta(schema_version="task_template:v0", generated_at="2025-12-06T00:00:00Z")
    anchors = [Anchor(origin="markdown", path=template_id, section="Goal")]
    return TemplateSummary(
        identity=identity,
        capabilities=[capability],
        dependencies=[dependency],
        lifecycle=lifecycle,
        anchors=anchors,
        projection=projection,
        meta=summary_meta,
    )


def _make_instance(summary: TemplateSummary) -> TaskInstance:
    sections = [
        TemplateSection(name="Goal", canonical_name="goal", content="Define the grammar.", required=True, order=1)
    ]
    status = TaskInstanceStatus(
        state="in-progress",
        progress=[ProgressEntry(ts="2025-12-06T12:00:00Z", summary="Started", percent=10)],
    )
    anchors = [Anchor(origin="notebook", path="notebooks/task-shapes.ipynb[cells/4]", section="Goal")]
    meta = TaskInstanceMeta(
        created_at="2025-12-06T12:00:00Z",
        updated_at="2025-12-06T12:30:00Z",
        assigned_to="user:tim",
        projection_origin="notebook",
        schema_version="task_instance:v0",
    )
    return TaskInstance(
        id="instance:task-shape-draft",
        template_identity=summary.identity,
        template_summary=summary,
        instance_title="Draft Task Shape Grammar",
        sections=sections,
        status=status,
        anchors=anchors,
        meta=meta,
    )


def test_project_task_graph_emits_nodes_and_edges() -> None:
    summary = _make_template_summary()
    instance = _make_instance(summary)

    graph = project_task_graph(
        template_summaries=[summary],
        instances=[instance],
        generated_at="2025-12-06T23:00:00Z",
        provenance_source="local:cli",
    )
    nodes = {node["id"]: node for node in graph["nodes"]}
    template_node = nodes["docs/tasks/open/task_shape_projection.md"]
    assert template_node["kind"] == "template"
    assert template_node["template_summary"]["identity"]["human_title"] == "Task Shape Projection"

    capability_node = nodes["cap:task-grammar"]
    assert capability_node["kind"] == "capability"

    instance_node = nodes["instance:task-shape-draft"]
    assert instance_node["kind"] == "instance"
    assert instance_node["summary"] == "Draft Task Shape Grammar"

    edge_types = {edge["type"] for edge in graph["edges"]}
    assert {"enables", "depends_on", "instantiates"}.issubset(edge_types)

    assert graph["schema_version"] == "task_graph:v0"
    assert graph["generated_at"] == "2025-12-06T23:00:00Z"
    assert graph["provenance"]["source"] == "local:cli"


def test_project_task_graph_emits_snapshot_and_epoch_ids() -> None:
    summary = _make_template_summary()
    instance = _make_instance(summary)
    generated_at = "2025-12-06T23:00:00Z"
    provenance_source = "local:cli"

    graph = project_task_graph(
        template_summaries=[summary],
        instances=[instance],
        generated_at=generated_at,
        provenance_source=provenance_source,
    )

    snapshot_identity = graph["identity"]["snapshot"]
    epoch_identity = graph["identity"]["epoch"]
    snapshot_payload = {k: v for k, v in graph.items() if k != "identity"}
    snapshot_canonical = canonicalize_snapshot(
        snapshot_payload, canonical_version=snapshot_identity["canonical_version"]
    )
    expected_snapshot_id = snapshot_id_from_snapshot(
        snapshot_payload, canonical_version=snapshot_identity["canonical_version"]
    )

    assert snapshot_identity["snapshot_id"] == expected_snapshot_id
    assert snapshot_identity["canonical_bytes"] == snapshot_canonical.decode("utf-8")

    epoch_header = epoch_identity["header"]
    epoch_canonical = canonicalize_epoch_header(epoch_header, canonical_version=epoch_identity["canonical_version"])
    expected_epoch_id = epoch_id_from_header(epoch_header, canonical_version=epoch_identity["canonical_version"])

    assert epoch_identity["epoch_id"] == expected_epoch_id
    assert epoch_identity["canonical_bytes"] == epoch_canonical.decode("utf-8")
