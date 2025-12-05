"""Tooling to serialize the discovered task-template corpus."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List

from rhizome.task_templates import TaskTemplate, discover_task_templates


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
            for key in sorted(template.sections):
                lines.append(f"  - {key}:")
                for line in template.sections[key].splitlines():
                    lines.append(f"    {line}")
        lines.append("")

    return "\n".join(lines)


def _render_json(templates: List[TaskTemplate]) -> str:
    return json.dumps([template.to_dict() for template in templates], indent=2, ensure_ascii=False)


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
    parser.add_argument("--out", type=Path, help="Write the catalog to a file instead of stdout")

    args = parser.parse_args(argv)

    templates = _resolve_templates(args.root, args.repo_root)
    if args.format == "json":
        content = _render_json(templates)
    else:
        content = _render_markdown(templates)

    if args.out:
        args.out.write_text(content, encoding="utf-8")
    else:
        sys.stdout.write(content)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
