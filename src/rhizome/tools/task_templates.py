"""Tooling to serialize the discovered task-template corpus."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import List

from rhizome.task_templates import TaskTemplate, discover_task_templates


def _current_timestamp() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _git_commit() -> str | None:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.SubprocessError:
        return None
    return result.stdout.strip() or None


def _build_catalog(
    templates: List[TaskTemplate],
    *,
    catalog_version: str | None = None,
    generated_at: str | None = None,
    provenance_source: str = "local:cli",
    provenance_commit: str | None = None,
    projection_origin: str = "markdown",
) -> dict:
    generated_at = generated_at or _current_timestamp()
    catalog_version = catalog_version or generated_at
    provenance = {
        "source": provenance_source,
        "commit": provenance_commit or _git_commit(),
    }
    summaries = [
        template.to_summary(generated_at=generated_at, projection_origin=projection_origin)
        for template in templates
    ]
    summaries.sort(key=lambda entry: entry["identity"]["file_id"])
    return {
        "schema_version": "task_template_catalog:v0",
        "catalog_version": catalog_version,
        "generated_at": generated_at,
        "provenance": provenance,
        "templates": summaries,
    }


def _render_markdown(templates: List[TaskTemplate]) -> str:
    lines: List[str] = ["# Task Template Catalog", ""]

    for template in templates:
        lines.append(f"## {template.title}")
        lines.append(f"- id: {template.id}")
        lines.append(f"- path: {template.path}")
        if template.status:
            lines.append(f"- status: {template.status}")
        if template.metadata:
            lines.append("- metadata:")
            for key in sorted(template.metadata):
                value = template.metadata[key]
                if isinstance(value, list):
                    lines.append(f"  - {key}:")
                    for item in value:
                        lines.append(f"    - {item}")
                else:
                    lines.append(f"  - {key}: {value}")
        if template.sections:
            lines.append("- sections:")
            for section in template.sections:
                lines.append(f"  - {section.name}:")
                for line in section.content.splitlines():
                    lines.append(f"    {line}")
        lines.append("")

    return "\n".join(lines)


def _render_json(
    templates: List[TaskTemplate],
    *,
    catalog_version: str | None = None,
    generated_at: str | None = None,
    provenance_source: str = "local:cli",
    provenance_commit: str | None = None,
    projection_origin: str = "markdown",
) -> str:
    catalog = _build_catalog(
        templates,
        catalog_version=catalog_version,
        generated_at=generated_at,
        provenance_source=provenance_source,
        provenance_commit=provenance_commit,
        projection_origin=projection_origin,
    )
    return json.dumps(catalog, indent=2, ensure_ascii=False)


def _resolve_templates(root: Path | None, repo_root: Path | None) -> List[TaskTemplate]:
    return sorted(
        discover_task_templates(root=root, repo_root=repo_root),
        key=lambda template: template.id,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Serialize Rhizome task templates")
    parser.add_argument("--root", type=Path, default=Path("docs/tasks"), help="Root directory containing task docs")
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path("."),
        help="Repository root used to compute template identifiers",
    )
    parser.add_argument(
        "--format",
        choices=("json", "md"),
        default="json",
        help="Output format (json or md)",
    )
    parser.add_argument("--catalog-version", help="Catalog version label (defaults to generated timestamp)")
    parser.add_argument("--generated-at", help="ISO 8601 timestamp used for catalog generation metadata")
    parser.add_argument(
        "--provenance-source",
        default="local:cli",
        help="Label describing the projection source (default: local:cli)",
    )
    parser.add_argument("--provenance-commit", help="Optional git commit hash to record in provenance")
    parser.add_argument("--projection-origin", default="markdown", help="Canonical projection origin string")
    parser.add_argument("--out", type=Path, help="Write the catalog to a file instead of stdout")

    args = parser.parse_args(argv)

    templates = _resolve_templates(args.root, args.repo_root)
    if args.format == "json":
        content = _render_json(
            templates,
            catalog_version=args.catalog_version,
            generated_at=args.generated_at,
            provenance_source=args.provenance_source,
            provenance_commit=args.provenance_commit,
            projection_origin=args.projection_origin,
        )
    else:
        content = _render_markdown(templates)

    if args.out:
        args.out.write_text(content, encoding="utf-8")
    else:
        sys.stdout.write(content)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
