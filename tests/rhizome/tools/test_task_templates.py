from pathlib import Path
import json

from rhizome.tools import task_templates


def _write_task(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.strip() + "\n", encoding="utf-8")


def test_cli_serializes_json(capsys, tmp_path: Path) -> None:
    task_dir = tmp_path / "docs/tasks/open"
    task_path = task_dir / "sample-task.md"
    _write_task(
        task_path,
        """
# Task: Sample Task

- Category: Example

## Goal
Do the sample work

## Status
Draft
""",
    )

    rv = task_templates.main(
        [
            "--root",
            str(tmp_path / "docs/tasks"),
            "--repo-root",
            str(tmp_path),
            "--generated-at",
            "2025-01-01T00:00:00Z",
            "--catalog-version",
            "test-catalog",
            "--provenance-source",
            "tests",
            "--provenance-commit",
            "fixture",
        ]
    )
    assert rv == 0
    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert payload["schema_version"] == "task_template_catalog:v0"
    assert payload["generated_at"] == "2025-01-01T00:00:00Z"
    assert payload["catalog_version"] == "test-catalog"
    template = payload["templates"][0]
    assert template["identity"]["human_title"] == "Task: Sample Task"
    assert template["lifecycle"]["state"] == "Draft"
    assert template["capabilities"] == []
    assert template["dependencies"] == []


def test_cli_serializes_markdown(tmp_path: Path) -> None:
    task_dir = tmp_path / "docs/tasks/closed"
    task_path = task_dir / "closed.md"
    _write_task(
        task_path,
        """
# Task: Close It

- Status: Done

## Goal
Wrap up this work
""",
    )

    output_path = tmp_path / "catalog.md"
    rv = task_templates.main(
        [
            "--root",
            str(tmp_path / "docs/tasks"),
            "--repo-root",
            str(tmp_path),
            "--format",
            "md",
            "--out",
            str(output_path),
        ]
    )
    assert rv == 0
    text = output_path.read_text(encoding="utf-8")
    assert "# Task Template Catalog" in text
    assert "## Task: Close It" in text


def test_fixture_catalog_matches_expected() -> None:
    fixture_root = Path("tests/data/task_templates")
    catalog_path = fixture_root / "catalog.json"
    expected = json.loads(catalog_path.read_text(encoding="utf-8"))

    templates = task_templates._resolve_templates(fixture_root / "docs/tasks", fixture_root)
    rendered = task_templates._build_catalog(
        templates,
        catalog_version="fixtures",
        generated_at="2025-01-01T00:00:00Z",
        provenance_source="tests",
        provenance_commit="fixture-commit",
        projection_origin="markdown",
    )

    assert rendered == expected
