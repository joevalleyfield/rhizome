import json

from rhizome.task_identity import stable_template_uuid
from rhizome.tools.identity_debugger import collect_identity_records, evaluate_identities, format_text_report


def test_identity_debugger_detects_duplicates_and_missing(tmp_path):
    catalog_path = tmp_path / "catalog.json"
    catalog = {
        "templates": [
            {
                "identity": {"file_id": "docs/tasks/open/a.md", "human_title": "A", "stable_uuid": "uuid-1"},
                "anchors": [{"path": "docs/tasks/open/a.md"}],
                "meta": {"schema_version": "task_template:v0"},
                "projection": {"origin": "markdown"},
            },
            {
                "identity": {"file_id": "docs/tasks/open/a.md", "human_title": "A duplicate", "stable_uuid": None},
                "anchors": [],
                "meta": {"schema_version": "task_template:v0"},
                "projection": {"origin": "generated"},
            },
        ]
    }
    catalog_path.write_text(json.dumps(catalog), encoding="utf-8")

    graph_path = tmp_path / "graph.json"
    graph = {
        "nodes": [
            {
                "id": "node-1",
                "identity": {"file_id": "docs/tasks/open/b.md", "human_title": "B", "stable_uuid": "uuid-1"},
                "meta": {"schema_version": "task:v0", "projection_origin": "markdown"},
            }
        ]
    }
    graph_path.write_text(json.dumps(graph), encoding="utf-8")

    records = collect_identity_records(
        template_catalog=catalog_path,
        task_graph=graph_path,
        tasks_root=None,
    )
    report = evaluate_identities(records)

    kinds = [issue["kind"] for issue in report["issues"]]
    assert "duplicate_file_id" in kinds
    assert "duplicate_stable_uuid" in kinds
    assert "stable_uuid_mismatch" in kinds
    assert "missing_stable_uuid" in kinds
    assert "missing_anchors" in kinds
    assert "projection_origin_mismatch" in kinds

    # Ensure text formatting produces a deterministic summary line.
    text_report = format_text_report(report)
    assert "Identity Debugger" in text_report
    assert "Issues:" in text_report


def test_identity_debugger_allows_missing_switches(tmp_path):
    catalog_path = tmp_path / "catalog.json"
    catalog = {"templates": [{"identity": {"file_id": "a.md", "human_title": "A", "stable_uuid": None}}]}
    catalog_path.write_text(json.dumps(catalog), encoding="utf-8")

    records = collect_identity_records(template_catalog=catalog_path, task_graph=None, tasks_root=None)
    report = evaluate_identities(
        records,
        allow_missing_uuids=True,
        allow_missing_anchors=True,
        allow_missing_schema_version=True,
        allow_missing_projection_origin=True,
    )
    assert report["issues"] == []


def test_identity_debugger_schema_and_projection_drift(tmp_path):
    catalog_path = tmp_path / "catalog.json"
    uuid_c = stable_template_uuid("c.md")
    catalog = {
        "templates": [
            {
                "identity": {"file_id": "c.md", "human_title": "C", "stable_uuid": uuid_c},
                "anchors": [{"path": "c.md"}],
                "meta": {"schema_version": "task_template:v0"},
                "projection": {"origin": "markdown"},
            }
        ]
    }
    catalog_path.write_text(json.dumps(catalog), encoding="utf-8")

    graph_path = tmp_path / "graph.json"
    graph = {
        "nodes": [
            {
                "id": "node-c",
                "identity": {"file_id": "c.md", "human_title": "C", "stable_uuid": uuid_c},
                "meta": {"schema_version": "task_template:v1", "projection_origin": "notebook"},
            }
        ]
    }
    graph_path.write_text(json.dumps(graph), encoding="utf-8")

    records = collect_identity_records(template_catalog=catalog_path, task_graph=graph_path, tasks_root=None)
    report = evaluate_identities(records)

    kinds = [issue["kind"] for issue in report["issues"]]
    assert "schema_version_mismatch" in kinds
    assert "projection_origin_mismatch" in kinds
