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
""",
    )

    rv = task_templates.main(["--root", str(tmp_path / "docs/tasks"), "--repo-root", str(tmp_path)])
    assert rv == 0
    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert isinstance(payload, list)
    assert payload[0]["title"] == "Task: Sample Task"
    assert payload[0]["metadata"]["Category"] == "Example"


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


def test_artifact_matches_rendered_catalog() -> None:
    catalog_path = Path("artifacts/task-template-catalog.json")
    assert catalog_path.exists(), "catalog artifact missing; run the CLI to generate it"

    templates = task_templates._resolve_templates(Path("docs/tasks"), Path("."))
    rendered = task_templates._render_json(templates)

    assert catalog_path.read_text(encoding="utf-8") == rendered
