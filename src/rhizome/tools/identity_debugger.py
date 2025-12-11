"""CLI for identity health reporting across templates, instances, and task graph."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Sequence

from rhizome.task_instances import TaskInstance, discover_task_instances


def _as_str(value: object) -> str | None:
    return value if isinstance(value, str) else None


@dataclass(frozen=True)
class IdentityRecord:
    source: str
    label: str
    file_id: str | None
    human_title: str | None
    stable_uuid: str | None
    anchors: List[str]
    schema_version: str | None

    def to_dict(self) -> Dict[str, object]:
        return {
            "source": self.source,
            "label": self.label,
            "file_id": self.file_id,
            "human_title": self.human_title,
            "stable_uuid": self.stable_uuid,
            "anchors": list(self.anchors),
            "schema_version": self.schema_version,
        }


@dataclass(frozen=True)
class IdentityIssue:
    kind: str
    severity: str
    value: str | None
    records: List[IdentityRecord]
    message: str

    def to_dict(self) -> Dict[str, object]:
        return {
            "kind": self.kind,
            "severity": self.severity,
            "value": self.value,
            "message": self.message,
            "records": [record.to_dict() for record in self.records],
        }


def _records_from_template_catalog(path: Path) -> List[IdentityRecord]:
    data = json.loads(path.read_text(encoding="utf-8"))
    entries = data["templates"] if isinstance(data, dict) else data
    records: List[IdentityRecord] = []
    if not isinstance(entries, list):
        return records
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        identity = entry.get("identity") or {}
        meta = entry.get("meta") or {}
        anchors = entry.get("anchors") or []
        anchor_paths = [
            anchor["path"] for anchor in anchors if isinstance(anchor, dict) and isinstance(anchor.get("path"), str)
        ]
        records.append(
            IdentityRecord(
                source="template_catalog",
                label=_as_str(identity.get("file_id")) or _as_str(identity.get("human_title")) or "<template>",
                file_id=_as_str(identity.get("file_id")),
                human_title=_as_str(identity.get("human_title")),
                stable_uuid=_as_str(identity.get("stable_uuid")),
                anchors=anchor_paths,
                schema_version=_as_str(meta.get("schema_version")),
            )
        )
    return records


def _records_from_instances(instances: Sequence[TaskInstance]) -> List[IdentityRecord]:
    records: List[IdentityRecord] = []
    for instance in instances:
        template_identity = instance.template_identity
        anchors = [anchor.path for anchor in instance.anchors]
        records.append(
            IdentityRecord(
                source="task_instance",
                label=instance.id,
                file_id=template_identity.file_id,
                human_title=template_identity.human_title,
                stable_uuid=template_identity.stable_uuid,
                anchors=anchors,
                schema_version=instance.meta.schema_version,
            )
        )
    return records


def _records_from_graph(path: Path) -> List[IdentityRecord]:
    data = json.loads(path.read_text(encoding="utf-8"))
    nodes = data.get("nodes") if isinstance(data, dict) else None
    if not isinstance(nodes, list):
        return []
    records: List[IdentityRecord] = []
    for node in nodes:
        if not isinstance(node, dict):
            continue
        identity = node.get("identity") or {}
        meta = node.get("meta") or {}
        records.append(
            IdentityRecord(
                source="task_graph",
                label=_as_str(node.get("id")) or "<node>",
                file_id=_as_str(identity.get("file_id")),
                human_title=_as_str(identity.get("human_title")),
                stable_uuid=_as_str(identity.get("stable_uuid")),
                anchors=[],
                schema_version=_as_str(meta.get("schema_version")),
            )
        )
    return records


def collect_identity_records(
    *,
    template_catalog: Path | None,
    task_graph: Path | None,
    tasks_root: Path | None,
) -> List[IdentityRecord]:
    records: List[IdentityRecord] = []
    if template_catalog and template_catalog.exists():
        records.extend(_records_from_template_catalog(template_catalog))
    if tasks_root and tasks_root.exists():
        records.extend(_records_from_instances(discover_task_instances(tasks_root)))
    if task_graph and task_graph.exists():
        records.extend(_records_from_graph(task_graph))
    return records


def _find_duplicates(records: Iterable[IdentityRecord], attr: str) -> List[IdentityIssue]:
    buckets: Dict[str, List[IdentityRecord]] = {}
    for record in records:
        value = getattr(record, attr)
        if not value:
            continue
        buckets.setdefault(value, []).append(record)
    issues: List[IdentityIssue] = []
    for value, grouped in sorted(buckets.items(), key=lambda item: item[0]):
        if len(grouped) < 2:
            continue
        issues.append(
            IdentityIssue(
                kind=f"duplicate_{attr}",
                severity="error",
                value=value,
                records=grouped,
                message=f"Duplicate {attr.replace('_', ' ')} '{value}' across {len(grouped)} sources",
            )
        )
    return issues


def _find_missing_uuids(records: Sequence[IdentityRecord]) -> List[IdentityIssue]:
    missing = [record for record in records if not record.stable_uuid]
    if not missing:
        return []
    return [
        IdentityIssue(
            kind="missing_stable_uuid",
            severity="warning",
            value=None,
            records=missing,
            message=f"{len(missing)} identities missing stable_uuid",
        )
    ]


def _find_anchor_gaps(records: Sequence[IdentityRecord]) -> List[IdentityIssue]:
    candidates = [record for record in records if record.source in {"template_catalog", "task_instance"}]
    gaps = [record for record in candidates if not record.anchors]
    if not gaps:
        return []
    return [
        IdentityIssue(
            kind="missing_anchors",
            severity="warning",
            value=None,
            records=gaps,
            message=f"{len(gaps)} records have no anchors",
        )
    ]


def _find_schema_gaps(records: Sequence[IdentityRecord]) -> List[IdentityIssue]:
    gaps = [record for record in records if not record.schema_version]
    if not gaps:
        return []
    return [
        IdentityIssue(
            kind="missing_schema_version",
            severity="warning",
            value=None,
            records=gaps,
            message=f"{len(gaps)} records missing schema_version",
        )
    ]


def evaluate_identities(
    records: Sequence[IdentityRecord],
    *,
    allow_missing_uuids: bool = False,
    allow_missing_anchors: bool = False,
    allow_missing_schema_version: bool = False,
) -> Dict[str, object]:
    issues: List[IdentityIssue] = []
    issues.extend(_find_duplicates(records, "file_id"))
    issues.extend(_find_duplicates(records, "stable_uuid"))
    if not allow_missing_uuids:
        issues.extend(_find_missing_uuids(records))
    if not allow_missing_anchors:
        issues.extend(_find_anchor_gaps(records))
    if not allow_missing_schema_version:
        issues.extend(_find_schema_gaps(records))
    issues.sort(key=lambda issue: (issue.severity, issue.kind, issue.value or ""))
    return {
        "records": [record.to_dict() for record in records],
        "issues": [issue.to_dict() for issue in issues],
        "summary": {
            "records": len(records),
            "issues": len(issues),
            "errors": sum(1 for issue in issues if issue.severity == "error"),
            "warnings": sum(1 for issue in issues if issue.severity == "warning"),
        },
    }


def _format_record(record: IdentityRecord) -> str:
    parts = [record.source, record.label]
    if record.file_id:
        parts.append(f"file_id={record.file_id}")
    if record.stable_uuid:
        parts.append(f"uuid={record.stable_uuid}")
    return " | ".join(parts)


def format_text_report(report: Dict[str, object]) -> str:
    summary = report.get("summary") or {}
    issues = report.get("issues") or []
    lines = [
        "Identity Debugger",
        f"Records: {summary.get('records', 0)}",
        f"Issues: {summary.get('issues', 0)} (errors={summary.get('errors', 0)}, warnings={summary.get('warnings', 0)})",
    ]
    if not issues:
        lines.append("No identity issues detected.")
        return "\n".join(lines)
    lines.append("")
    for issue in issues:
        if not isinstance(issue, dict):
            continue
        lines.append(f"[{issue.get('severity')}] {issue.get('message')}")
        for record in issue.get("records", []):
            if not isinstance(record, dict):
                continue
            lines.append(f"  - {_format_record(IdentityRecord(**{**record, 'anchors': record.get('anchors', [])}))}")
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Identity health report for task templates/instances/graph.")
    parser.add_argument(
        "--catalog",
        type=Path,
        default=Path("artifacts/task-template-catalog.json"),
        help="Path to task template catalog (JSON).",
    )
    parser.add_argument(
        "--graph",
        type=Path,
        default=Path("artifacts/task-graph.json"),
        help="Path to task graph artifact (JSON).",
    )
    parser.add_argument(
        "--tasks-root",
        type=Path,
        default=Path("docs/tasks/instances"),
        help="Path to task instances root.",
    )
    parser.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        help="Output format.",
    )
    parser.add_argument(
        "--allow-missing-uuids",
        action="store_true",
        help="Ignore missing stable_uuid issues (useful while identities are being seeded).",
    )
    parser.add_argument(
        "--allow-missing-anchors",
        action="store_true",
        help="Ignore missing anchor issues.",
    )
    parser.add_argument(
        "--allow-missing-schema-version",
        action="store_true",
        help="Ignore missing schema_version issues.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Return non-zero if any issues are detected.",
    )
    args = parser.parse_args(argv)

    records = collect_identity_records(
        template_catalog=args.catalog,
        task_graph=args.graph,
        tasks_root=args.tasks_root,
    )
    report = evaluate_identities(
        records,
        allow_missing_uuids=args.allow_missing_uuids,
        allow_missing_anchors=args.allow_missing_anchors,
        allow_missing_schema_version=args.allow_missing_schema_version,
    )
    if args.format == "json":
        print(json.dumps(report, indent=2))
    else:
        print(format_text_report(report))
    if args.strict and report["issues"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
