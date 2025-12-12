"""CLI for identity health reporting across templates, instances, and task graph."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Sequence

from rhizome.task_instances import TaskInstance, discover_task_instances
from rhizome.task_identity import validate_template_uuid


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
    anchor_origins: List[str]
    schema_version: str | None
    projection_origin: str | None
    projection_path: str | None

    def to_dict(self) -> Dict[str, object]:
        return {
            "source": self.source,
            "label": self.label,
            "file_id": self.file_id,
            "human_title": self.human_title,
            "stable_uuid": self.stable_uuid,
            "anchors": list(self.anchors),
            "anchor_origins": list(self.anchor_origins),
            "schema_version": self.schema_version,
            "projection_origin": self.projection_origin,
            "projection_path": self.projection_path,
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
        projection = entry.get("projection") or {}
        anchor_paths = [
            anchor["path"] for anchor in anchors if isinstance(anchor, dict) and isinstance(anchor.get("path"), str)
        ]
        anchor_origins = [
            anchor["origin"] for anchor in anchors if isinstance(anchor, dict) and isinstance(anchor.get("origin"), str)
        ]
        records.append(
            IdentityRecord(
                source="template_catalog",
                label=_as_str(identity.get("file_id")) or _as_str(identity.get("human_title")) or "<template>",
                file_id=_as_str(identity.get("file_id")),
                human_title=_as_str(identity.get("human_title")),
                stable_uuid=_as_str(identity.get("stable_uuid")),
                anchors=anchor_paths,
                anchor_origins=anchor_origins,
                schema_version=_as_str(meta.get("schema_version")),
                projection_origin=_as_str(projection.get("origin")),
                projection_path=_as_str(projection.get("path")),
            )
        )
    return records


def _records_from_instances(instances: Sequence[TaskInstance]) -> List[IdentityRecord]:
    records: List[IdentityRecord] = []
    for instance in instances:
        template_identity = instance.template_identity
        anchors = [anchor.path for anchor in instance.anchors]
        anchor_origins = [anchor.origin for anchor in instance.anchors if anchor.origin]
        records.append(
            IdentityRecord(
                source="task_instance",
                label=instance.id,
                file_id=template_identity.file_id,
                human_title=template_identity.human_title,
                stable_uuid=template_identity.stable_uuid,
                anchors=anchors,
                anchor_origins=anchor_origins,
                schema_version=instance.meta.schema_version,
                projection_origin=instance.meta.projection_origin,
                projection_path=instance.template_summary.projection.path,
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
                anchor_origins=[],
                schema_version=_as_str(meta.get("schema_version")),
                projection_origin=_as_str(meta.get("projection_origin")),
                projection_path=None,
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
        if attr == "file_id":
            uuids = sorted({rec.stable_uuid for rec in grouped if rec.stable_uuid})
            titles = sorted({rec.human_title for rec in grouped if rec.human_title})
            if len(uuids) <= 1 and len(titles) <= 1:
                continue
            message = f"Conflicting identities for file_id '{value}' (uuids={', '.join(uuids) or '[]'}, titles={', '.join(titles) or '[]'})"
        else:
            file_ids = sorted({rec.file_id for rec in grouped if rec.file_id})
            titles = sorted({rec.human_title for rec in grouped if rec.human_title})
            if len(file_ids) <= 1 and len(titles) <= 1:
                continue
            message = f"Conflicting identities for stable_uuid '{value}' (file_ids={', '.join(file_ids) or '[]'}, titles={', '.join(titles) or '[]'})"
        issues.append(
            IdentityIssue(
                kind=f"duplicate_{attr}",
                severity="error",
                value=value,
                records=grouped,
                message=message,
            )
        )
    return issues


def _find_uuid_mismatch(records: Sequence[IdentityRecord]) -> List[IdentityIssue]:
    mismatches: List[IdentityIssue] = []
    conflicts: List[IdentityIssue] = []
    by_file: Dict[str, List[IdentityRecord]] = {}
    values_by_file: Dict[str, List[str]] = {}
    for record in records:
        if record.file_id:
            by_file.setdefault(record.file_id, []).append(record)
        if record.file_id and record.stable_uuid:
            values_by_file.setdefault(record.file_id, []).append(record.stable_uuid)
            try:
                validate_template_uuid(record.file_id, record.stable_uuid)
            except ValueError as exc:
                mismatches.append(
                    IdentityIssue(
                        kind="stable_uuid_mismatch",
                        severity="error",
                        value=record.file_id,
                        records=[record],
                        message=str(exc),
                    )
                )
    for file_id, values in values_by_file.items():
        unique = sorted(set(values))
        if len(unique) > 1:
            conflicts.append(
                IdentityIssue(
                    kind="stable_uuid_conflict",
                    severity="error",
                    value=file_id,
                    records=by_file.get(file_id, []),
                    message=f"{file_id} has {len(unique)} stable_uuid values: {', '.join(unique)}",
                )
            )
    return mismatches + conflicts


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


def _find_projection_gaps(records: Sequence[IdentityRecord]) -> List[IdentityIssue]:
    gaps = [record for record in records if not record.projection_origin]
    if not gaps:
        return []
    return [
        IdentityIssue(
            kind="missing_projection_origin",
            severity="warning",
            value=None,
            records=gaps,
            message=f"{len(gaps)} records missing projection_origin",
        )
    ]


def _find_projection_mismatch(records: Sequence[IdentityRecord]) -> List[IdentityIssue]:
    buckets: Dict[str, List[str]] = {}
    source_map: Dict[str, List[IdentityRecord]] = {}
    for record in records:
        key = record.file_id or record.stable_uuid
        if not key:
            continue
        buckets.setdefault(key, [])
        source_map.setdefault(key, [])
        origin = record.projection_origin or ""
        if origin:
            buckets[key].append(origin)
        source_map[key].append(record)
    issues: List[IdentityIssue] = []
    for key, origins in buckets.items():
        unique = sorted(set(origin for origin in origins if origin))
        if len(unique) <= 1:
            continue
        issues.append(
            IdentityIssue(
                kind="projection_origin_mismatch",
                severity="warning",
                value=key,
                records=source_map.get(key, []),
                message=f"Projection origin drift for {key}: {', '.join(unique)}",
            )
        )
    return issues


def _find_projection_path_mismatch(records: Sequence[IdentityRecord]) -> List[IdentityIssue]:
    buckets: Dict[str, List[str]] = {}
    source_map: Dict[str, List[IdentityRecord]] = {}
    for record in records:
        key = record.file_id or record.stable_uuid
        if not key or not record.projection_path:
            continue
        buckets.setdefault(key, [])
        source_map.setdefault(key, [])
        buckets[key].append(record.projection_path)
        source_map[key].append(record)
    issues: List[IdentityIssue] = []
    for key, paths in buckets.items():
        unique = sorted(set(path for path in paths if path))
        if len(unique) <= 1:
            continue
        issues.append(
            IdentityIssue(
                kind="projection_path_mismatch",
                severity="warning",
                value=key,
                records=source_map.get(key, []),
                message=f"Projection path drift for {key}: {', '.join(unique)}",
            )
        )
    return issues


def _find_projection_anchor_mismatch(records: Sequence[IdentityRecord]) -> List[IdentityIssue]:
    issues: List[IdentityIssue] = []
    for record in records:
        if not record.projection_origin or not record.anchor_origins:
            continue
        if record.projection_origin in record.anchor_origins:
            continue
        issues.append(
            IdentityIssue(
                kind="projection_anchor_mismatch",
                severity="warning",
                value=record.file_id or record.stable_uuid,
                records=[record],
                message=f"Projection origin {record.projection_origin} not present in anchors for {record.label}",
            )
        )
    return issues


def _find_schema_mismatch(records: Sequence[IdentityRecord]) -> List[IdentityIssue]:
    buckets: Dict[str, Dict[str, List[str]]] = {}
    source_map: Dict[str, List[IdentityRecord]] = {}
    for record in records:
        key = record.file_id or record.stable_uuid
        if not key or not record.schema_version:
            continue
        family = record.schema_version.split(":", 1)[0]
        buckets.setdefault(key, {}).setdefault(family, [])
        source_map.setdefault(key, [])
        buckets[key][family].append(record.schema_version)
        source_map[key].append(record)
    issues: List[IdentityIssue] = []
    for key, families in buckets.items():
        for family, versions in families.items():
            unique = sorted(set(versions))
            if len(unique) <= 1:
                continue
            issues.append(
                IdentityIssue(
                    kind="schema_version_mismatch",
                    severity="warning",
                    value=key,
                    records=source_map.get(key, []),
                    message=f"Schema version drift for {key} ({family}): {', '.join(unique)}",
                )
            )
    return issues


def evaluate_identities(
    records: Sequence[IdentityRecord],
    *,
    allow_missing_uuids: bool = False,
    allow_missing_anchors: bool = False,
    allow_missing_schema_version: bool = False,
    allow_missing_projection_origin: bool = False,
) -> Dict[str, object]:
    issues: List[IdentityIssue] = []
    issues.extend(_find_duplicates(records, "file_id"))
    issues.extend(_find_duplicates(records, "stable_uuid"))
    issues.extend(_find_uuid_mismatch(records))
    if not allow_missing_uuids:
        issues.extend(_find_missing_uuids(records))
    if not allow_missing_anchors:
        issues.extend(_find_anchor_gaps(records))
    if not allow_missing_schema_version:
        issues.extend(_find_schema_gaps(records))
    if not allow_missing_projection_origin:
        issues.extend(_find_projection_gaps(records))
    issues.extend(_find_projection_mismatch(records))
    issues.extend(_find_projection_path_mismatch(records))
    issues.extend(_find_projection_anchor_mismatch(records))
    issues.extend(_find_schema_mismatch(records))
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
    if record.projection_origin:
        parts.append(f"origin={record.projection_origin}")
    if record.projection_path:
        parts.append(f"path={record.projection_path}")
    return " | ".join(parts)


def _record_from_dict(data: Dict[str, object]) -> IdentityRecord:
    return IdentityRecord(
        source=_as_str(data.get("source")) or "<unknown>",
        label=_as_str(data.get("label")) or "<record>",
        file_id=_as_str(data.get("file_id")),
        human_title=_as_str(data.get("human_title")),
        stable_uuid=_as_str(data.get("stable_uuid")),
        anchors=[anchor for anchor in data.get("anchors", []) if isinstance(anchor, str)],
        anchor_origins=[origin for origin in data.get("anchor_origins", []) if isinstance(origin, str)],
        schema_version=_as_str(data.get("schema_version")),
        projection_origin=_as_str(data.get("projection_origin")),
        projection_path=_as_str(data.get("projection_path")),
    )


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
            lines.append(f"  - {_format_record(_record_from_dict(record))}")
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
        "--allow-missing-projection",
        action="store_true",
        help="Ignore missing projection_origin issues.",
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
        allow_missing_projection_origin=args.allow_missing_projection,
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
