"""Construct the unified TaskGraph projection."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Dict, Iterable, List, Optional

from rhizome.canonical_snapshot import (
    CANONICAL_VERSION,
    canonicalize_epoch_header,
    canonicalize_snapshot,
    epoch_id_from_header,
    snapshot_id_from_snapshot,
)
from rhizome.task_instance_projection import identity_to_mapping, template_summary_to_mapping
from rhizome.task_instances import (
    DependencyRef,
    TemplateCapability,
    TemplateIdentity,
    TemplateSummary,
    TaskInstance,
)
from rhizome.task_identity import stable_template_uuid, validate_template_uuid


def _require_template_uuid(identity: TemplateIdentity) -> str:
    if not identity.file_id:
        raise ValueError("template identity missing file_id; cannot derive stable_uuid")
    expected = validate_template_uuid(identity.file_id, identity.stable_uuid)
    if not identity.stable_uuid:
        raise ValueError(f"template identity {identity.file_id} missing stable_uuid (expected {expected})")
    return identity.stable_uuid


def project_task_graph(
    *,
    template_summaries: Iterable[TemplateSummary],
    instances: Iterable[TaskInstance],
    generated_at: Optional[str] = None,
    provenance_source: str = "local:cli",
    provenance_commit: Optional[str] = None,
) -> Dict[str, object]:
    generated_at = generated_at or _current_timestamp()
    nodes_by_id: Dict[str, Dict[str, object]] = {}
    edges: List[Dict[str, object]] = []

    for summary in template_summaries:
        _require_template_uuid(summary.identity)
        template_id = _node_id_from_identity(summary.identity)
        if not template_id:
            continue
        nodes_by_id[template_id] = _build_template_node(summary, template_id)
        _add_capability_nodes(summary.capabilities, summary.projection.origin, nodes_by_id, edges, template_id)
        _add_dependency_edges(summary.dependencies, edges, template_id)

    for instance in instances:
        _require_template_uuid(instance.template_identity)
        summary_identity = instance.template_summary.identity
        _require_template_uuid(summary_identity)
        if summary_identity.file_id and summary_identity.file_id != instance.template_identity.file_id:
            raise ValueError(
                f"template_summary.identity.file_id mismatch for {instance.id}: "
                f"{summary_identity.file_id} != {instance.template_identity.file_id}"
            )
        if summary_identity.stable_uuid != instance.template_identity.stable_uuid:
            raise ValueError(
                f"template_summary.identity.stable_uuid mismatch for {instance.id}: "
                f"{summary_identity.stable_uuid} != {instance.template_identity.stable_uuid}"
            )
        template_id = _node_id_from_identity(instance.template_identity)
        if not template_id:
            continue
        nodes_by_id[instance.id] = _build_instance_node(instance)
        edges.append(_build_edge("instantiates", template_id, instance.id, instance.instance_title))

    ordered_nodes = [nodes_by_id[node_id] for node_id in sorted(nodes_by_id)]
    edges.sort(key=lambda entry: entry["id"])

    snapshot_payload = {
        "schema_version": "task_graph:v0",
        "generated_at": generated_at,
        "provenance": {"source": provenance_source, "commit": provenance_commit},
        "nodes": ordered_nodes,
        "edges": edges,
    }

    snapshot_identity = _snapshot_identity(snapshot_payload)
    epoch_header = _epoch_header(snapshot_identity["snapshot_id"], generated_at, provenance_source, provenance_commit)
    epoch_identity = _epoch_identity(epoch_header)

    return {
        **snapshot_payload,
        "identity": {
            "snapshot": snapshot_identity,
            "epoch": {**epoch_identity, "header": epoch_header},
        },
    }


def _build_template_node(summary: TemplateSummary, node_id: str) -> Dict[str, object]:
    return {
        "id": node_id,
        "kind": "template",
        "identity": identity_to_mapping(summary.identity),
        "meta": {
            "schema_version": summary.meta.schema_version,
            "type": "task_template",
            "projection_origin": summary.projection.origin,
        },
        "tags": [],
        "summary": summary.identity.human_title,
        "template_summary": template_summary_to_mapping(summary),
    }


def _build_instance_node(instance: TaskInstance) -> Dict[str, object]:
    return {
        "id": instance.id,
        "kind": "instance",
        "identity": identity_to_mapping(instance.template_identity),
        "meta": {
            "schema_version": instance.meta.schema_version,
            "type": "task_instance",
            "projection_origin": instance.meta.projection_origin,
        },
        "tags": [],
        "summary": instance.instance_title,
        "template_summary": template_summary_to_mapping(instance.template_summary),
    }


def _add_capability_nodes(
    capabilities: List[TemplateCapability],
    projection_origin: Optional[str],
    nodes_by_id: Dict[str, Dict[str, object]],
    edges: List[Dict[str, object]],
    template_id: str,
) -> None:
    for capability in capabilities:
        if capability.id not in nodes_by_id:
            nodes_by_id[capability.id] = _build_capability_node(capability, projection_origin)
        edges.append(_build_edge("enables", template_id, capability.id, capability.description))


def _build_capability_node(capability: TemplateCapability, projection_origin: Optional[str]) -> Dict[str, object]:
    identity = TemplateIdentity(
        file_id=capability.id,
        human_title=capability.name,
        stable_uuid=stable_template_uuid(capability.id),
    )
    return {
        "id": capability.id,
        "kind": "capability",
        "identity": identity_to_mapping(identity),
        "meta": {
            "schema_version": "capability:v0",
            "type": "capability",
            "projection_origin": projection_origin,
        },
        "tags": [],
        "summary": capability.name,
    }


def _add_dependency_edges(dependencies: List[DependencyRef], edges: List[Dict[str, object]], template_id: str) -> None:
    for dependency in dependencies:
        target_id = _node_id_from_identity(dependency.target)
        if not target_id:
            continue
        edges.append(_build_edge(dependency.type or "depends_on", template_id, target_id, dependency.description))


def _node_id_from_identity(identity: TemplateIdentity) -> Optional[str]:
    return identity.file_id or identity.human_title or identity.stable_uuid


def _build_edge(edge_type: str, from_id: str, to_id: str, description: Optional[str]) -> Dict[str, object]:
    edge: Dict[str, object] = {
        "id": f"edge:{edge_type}:{from_id}->{to_id}",
        "from": from_id,
        "to": to_id,
        "type": edge_type,
        "meta": {"projection_origin": "task_graph"},
    }
    if description:
        edge["description"] = description
    return edge


def _current_timestamp() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _snapshot_identity(snapshot_payload: Dict[str, object]) -> Dict[str, object]:
    canonical_bytes = canonicalize_snapshot(snapshot_payload, canonical_version=CANONICAL_VERSION)
    snapshot_id = snapshot_id_from_snapshot(snapshot_payload, canonical_version=CANONICAL_VERSION)
    return {
        "canonical_version": CANONICAL_VERSION,
        "canonical_bytes": canonical_bytes.decode("utf-8"),
        "snapshot_id": snapshot_id,
    }


def _epoch_header(
    snapshot_id: str, generated_at: str, provenance_source: str, provenance_commit: Optional[str]
) -> Dict[str, object]:
    return {
        "schema_version": "task_graph_epoch:v0",
        "snapshot_id": snapshot_id,
        "generated_at": generated_at,
        "provenance": {"source": provenance_source, "commit": provenance_commit},
    }


def _epoch_identity(epoch_header: Dict[str, object]) -> Dict[str, object]:
    canonical_bytes = canonicalize_epoch_header(epoch_header, canonical_version=CANONICAL_VERSION)
    epoch_id = epoch_id_from_header(epoch_header, canonical_version=CANONICAL_VERSION)
    return {
        "canonical_version": CANONICAL_VERSION,
        "canonical_bytes": canonical_bytes.decode("utf-8"),
        "epoch_id": epoch_id,
    }
