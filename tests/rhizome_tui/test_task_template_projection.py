from pathlib import Path
from typing import List

from rhizome.graph import BackboneGraph
from rhizome.task_templates import TaskTemplate, TemplateSection
from rhizome_tui.projection import TaskTemplateProjection


def _entries_from_sections(sections: dict[str, str]) -> List[TemplateSection]:
    entries: List[TemplateSection] = []
    for order, (name, content) in enumerate(sections.items()):
        canonical = name.strip().lower().replace(" ", "-")
        entries.append(
            TemplateSection(
                name=name,
                canonical_name=canonical,
                content=content,
                required=False,
                order=order,
            )
        )
    return entries


def _make_template(
    id_value: str,
    title: str,
    *,
    metadata: dict | None = None,
    sections: dict | None = None,
    status: str | None = None,
) -> TaskTemplate:
    return TaskTemplate(
        id=id_value,
        title=title,
        path=Path(id_value),
        metadata=metadata or {},
        sections=_entries_from_sections(sections or {}),
        status=status,
    )


def test_task_template_projection_tree_and_detail(monkeypatch) -> None:
    open_template = _make_template(
        "docs/tasks/open/focus.md",
        "Focus Task",
        metadata={"Category": "Open", "Enables": ["projection"]},
        sections={"Goal": "Surface the templates"},
        status="Draft",
    )
    closed_template = _make_template(
        "docs/tasks/closed/close.md",
        "Close Task",
        metadata={"Category": "Closed", "Depends on": ["sample.md"]},
        sections={"Goal": "Lock the results"},
        status="Done",
    )

    monkeypatch.setattr(
        "rhizome_tui.projection.discover_task_templates", lambda: [open_template, closed_template]
    )

    projection = TaskTemplateProjection()
    tree = projection.render_tree(BackboneGraph())
    root = tree.roots[0]
    assert root.label == "Task Templates"
    assert [child.node_id for child in root.children] == [
        "docs/tasks/closed/close.md",
        "docs/tasks/open/focus.md",
    ]

    detail = projection.render_detail("docs/tasks/open/focus.md", BackboneGraph())
    assert "Focus Task" in detail
    assert "metadata:" in detail
    assert "sections:" in detail
    assert "Goal [" in detail

    missing = projection.render_detail("docs/tasks/open/missing.md", BackboneGraph())
    assert "not found" in missing
