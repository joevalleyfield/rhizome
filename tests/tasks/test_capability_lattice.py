from __future__ import annotations

from rhizome.capability_lattice import build_capability_lattice
from rhizome.task_instances import (
    Anchor,
    DependencyRef,
    TemplateCapability,
    TemplateIdentity,
    TemplateLifecycle,
    TemplateProjection,
    TemplateSummary,
    TemplateSummaryMeta,
)
from rhizome.task_identity import stable_template_uuid


def _make_summary(template_id: str, capability_ids: list[str], *, depends_on: list[str] | None = None) -> TemplateSummary:
    template_uuid = stable_template_uuid(template_id)
    identity = TemplateIdentity(file_id=template_id, human_title=template_id.title(), stable_uuid=template_uuid)
    capabilities = [
        TemplateCapability(
            id=cap_id,
            name=cap_id.replace("cap:", "").replace("-", " ").title(),
            description=f"Description for {cap_id}",
            introduced_by=identity,
        )
        for cap_id in capability_ids
    ]
    dependencies = [
        DependencyRef(
            type="depends_on",
            target=TemplateIdentity(file_id=target, human_title=None, stable_uuid=stable_template_uuid(target)),
            description=None,
        )
        for target in depends_on or []
    ]
    lifecycle = TemplateLifecycle(state="draft", progress_count=0)
    projection = TemplateProjection(origin="markdown", path=template_id)
    meta = TemplateSummaryMeta(schema_version="task_template:v0", generated_at="2025-01-02T00:00:00Z")
    return TemplateSummary(
        identity=identity,
        capabilities=capabilities,
        dependencies=dependencies,
        lifecycle=lifecycle,
        anchors=[Anchor(origin="markdown", path=template_id, section=None)],
        projection=projection,
        meta=meta,
    )


def test_build_capability_lattice_includes_capabilities_and_edges() -> None:
    summary_one = _make_summary(
        "docs/tasks/open/first.md",
        ["cap:first-cap", "cap:shared-cap"],
    )
    summary_two = _make_summary(
        "docs/tasks/open/second.md",
        ["cap:second-cap", "cap:shared-cap"],
        depends_on=["docs/tasks/open/first.md"],
    )

    lattice = build_capability_lattice(
        template_summaries=[summary_two, summary_one],
        generated_at="2025-01-03T00:00:00Z",
        provenance_source="tests",
        provenance_commit="fixture",
    )

    assert lattice["schema_version"] == "capability_lattice:v0"
    assert lattice["generated_at"] == "2025-01-03T00:00:00Z"
    assert lattice["provenance"]["source"] == "tests"
    assert lattice["provenance"]["commit"] == "fixture"

    nodes = {node["id"]: node for node in lattice["nodes"]}
    assert nodes["docs/tasks/open/first.md"]["kind"] == "template"
    assert nodes["cap:first-cap"]["kind"] == "capability"
    assert nodes["cap:shared-cap"]["summary"] == "Shared Cap"

    edge_types = {(edge["from"], edge["to"], edge["type"]) for edge in lattice["edges"]}
    assert ("docs/tasks/open/first.md", "cap:first-cap", "enables") in edge_types
    assert ("docs/tasks/open/second.md", "cap:shared-cap", "enables") in edge_types
    assert ("docs/tasks/open/second.md", "docs/tasks/open/first.md", "depends_on") in edge_types

    # Shared capability should be de-duplicated even when multiple templates list it.
    assert list(node_id for node_id in sorted(nodes) if node_id.startswith("cap:")).count("cap:shared-cap") == 1
