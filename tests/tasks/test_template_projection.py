from __future__ import annotations

from pathlib import Path
from textwrap import dedent

import pytest

from rhizome.task_templates import (
    discover_task_templates,
    parse_task_template,
    parse_task_template_payload,
)


def _write_task(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(dedent(content).lstrip(), encoding="utf-8")


def test_parse_task_template_metadata_and_sections(tmp_path: Path) -> None:
    task_dir = tmp_path / "docs/tasks/open"
    file_path = task_dir / "sample-task.md"
    _write_task(
        file_path,
        """
# Task: Sample Task

- Category: Example
- Depends on:
  - doc-one.md
  - doc-two.md
- Enables:
  - discovery

## Goal
Do the sample work

## Status
Draft
""",
    )

    template = parse_task_template(file_path, repo_root=tmp_path)

    assert template.id == "docs/tasks/open/sample-task.md"
    assert template.title == "Task: Sample Task"
    assert template.metadata["Category"] == "Example"
    assert template.metadata["Depends on"] == ["doc-one.md", "doc-two.md"]
    assert template.metadata["Enables"] == ["discovery"]
    goal_section = next(section for section in template.sections if section.name == "Goal")
    assert goal_section.content == "Do the sample work"
    assert goal_section.canonical_name == "goal"
    assert template.status == "Draft"


def test_discover_task_templates_returns_both_open_and_closed(tmp_path: Path) -> None:
    open_path = tmp_path / "docs/tasks/open/open-task.md"
    _write_task(
        open_path,
        """
# Task: Open Task

## Goal
Open goal
""",
    )

    closed_path = tmp_path / "docs/tasks/closed/closed-task.md"
    _write_task(
        closed_path,
        """
# Task: Closed Task

## Goal
Closed goal
""",
    )

    templates = discover_task_templates(
        root=tmp_path / "docs/tasks", repo_root=tmp_path
    )

    assert [template.id for template in templates] == [
        "docs/tasks/closed/closed-task.md",
        "docs/tasks/open/open-task.md",
    ]

    contents = {next(section for section in template.sections if section.name == "Goal").content for template in templates}
    assert contents == {
        "Open goal",
        "Closed goal",
    }


def test_payload_adapter_matches_markdown_normalization(tmp_path: Path) -> None:
    task_dir = tmp_path / "docs/tasks/open"
    file_path = task_dir / "sample-task.md"
    _write_task(
        file_path,
        """
# Task: Sample Task

- Category: Example
- Depends on:
  - doc-one.md
  - doc-two.md
- Enables:
  - discovery

## Goal
Do the sample work

## Deliverables
- One
- Two

## Exit Criteria
All done

## Status
Draft
""",
    )

    markdown_template = parse_task_template(file_path, repo_root=tmp_path)

    payload = {
        "id": "docs/tasks/open/sample-task.md",
        "title": "Task: Sample Task",
        "metadata": {
            "Category": "Example",
            "Depends on": ["doc-one.md", "doc-two.md"],
            "Enables": ["discovery"],
        },
        "sections": {
            "Goal": "Do the sample work",
            "Deliverables": "- One\n- Two",
            "Exit Criteria": "All done",
            "Status": "Draft",
        },
    }

    payload_template = parse_task_template_payload(payload, repo_root=tmp_path)

    assert payload_template.to_dict() == markdown_template.to_dict()
