"""CLI for generating the capability lattice artifact."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

from rhizome.capability_lattice import build_capability_lattice
from rhizome.task_instances import TemplateSummary, template_summary_from_mapping
from rhizome.task_templates import discover_task_templates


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


def _collect_template_summaries(
    root: Path,
    repo_root: Path,
    generated_at: str,
    projection_origin: str,
) -> List[TemplateSummary]:
    templates = sorted(discover_task_templates(root=root, repo_root=repo_root), key=lambda template: template.id)
    summaries: List[TemplateSummary] = []
    for template in templates:
        raw_summary = template.to_summary(generated_at=generated_at, projection_origin=projection_origin)
        summaries.append(template_summary_from_mapping(raw_summary))
    return summaries


def build_capabilities(
    *,
    templates_root: Path | None = None,
    repo_root: Path | None = None,
    generated_at: Optional[str] = None,
    projection_origin: str = "markdown",
    provenance_source: str = "local:cli",
    provenance_commit: Optional[str] = None,
) -> Dict[str, object]:
    templates_root = (templates_root or Path("docs/tasks")).resolve()
    repo_root_path = (repo_root or Path(".")).resolve()
    timestamp = generated_at or _current_timestamp()
    summaries = _collect_template_summaries(
        templates_root,
        repo_root_path,
        timestamp,
        projection_origin,
    )
    return build_capability_lattice(
        template_summaries=summaries,
        generated_at=timestamp,
        provenance_source=provenance_source,
        provenance_commit=provenance_commit,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Serialize the capability lattice")
    parser.add_argument("--templates-root", type=Path, default=Path("docs/tasks"), help="Root containing task templates")
    parser.add_argument("--repo-root", type=Path, default=Path("."), help="Repository root for computing template ids")
    parser.add_argument("--generated-at", help="ISO 8601 timestamp used for lattice generation metadata")
    parser.add_argument(
        "--projection-origin",
        default="markdown",
        help="Canonical projection origin string to record with template summaries",
    )
    parser.add_argument("--provenance-source", default="local:cli", help="Label describing the projection source")
    parser.add_argument("--provenance-commit", help="Optional git commit hash to record in provenance")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("artifacts/capability-lattice.json"),
        help="Write the capability lattice to a file instead of stdout",
    )

    args = parser.parse_args(argv)
    generated_at = args.generated_at or _current_timestamp()
    safe_commit = args.provenance_commit or _git_commit()
    lattice = build_capabilities(
        templates_root=args.templates_root,
        repo_root=args.repo_root,
        generated_at=generated_at,
        projection_origin=args.projection_origin,
        provenance_source=args.provenance_source,
        provenance_commit=safe_commit,
    )

    payload = json.dumps(lattice, indent=2, ensure_ascii=False)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(payload, encoding="utf-8")
    else:
        sys.stdout.write(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
