"""Project capabilities introduced by task templates into a lattice artifact."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Dict, Iterable, List, Optional

from rhizome.task_instances import DependencyRef, TemplateCapability, TemplateIdentity, TemplateSummary
from rhizome.task_instance_projection import identity_to_mapping
from rhizome.task_identity import stable_template_uuid


def build_capability_lattice(
    *,
    template_summaries: Iterable[TemplateSummary],
    generated_at: Optional[str] = None,
    provenance_source: str = "local:cli",
    provenance_commit: Optional[str] = None,
) -> Dict[str, object]:
    """Construct a capability lattice from template summaries."""

    generated_at = generated_at or _current_timestamp()
    nodes_by_id: Dict[str, Dict[str, object]] = {}
    edges: List[Dict[str, object]] = []

    for summary in template_summaries:
        template_id = _node_id_from_identity(summary.identity)
        if not template_id:
            continue
        if template_id not in nodes_by_id:
            nodes_by_id[template_id] = _build_template_node(summary, template_id)
        _add_capability_nodes(summary.capabilities, nodes_by_id, edges, template_id)
        _add_dependency_edges(summary.dependencies, edges, template_id)

    ordered_nodes = [nodes_by_id[node_id] for node_id in sorted(nodes_by_id)]
    edges.sort(key=lambda entry: entry["id"])

    return {
        "schema_version": "capability_lattice:v0",
        "generated_at": generated_at,
        "provenance": {"source": provenance_source, "commit": provenance_commit},
        "nodes": ordered_nodes,
        "edges": edges,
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
        "summary": summary.identity.human_title,
    }


def _add_capability_nodes(
    capabilities: List[TemplateCapability],
    nodes_by_id: Dict[str, Dict[str, object]],
    edges: List[Dict[str, object]],
    template_id: str,
) -> None:
    for capability in capabilities:
        if capability.id not in nodes_by_id:
            nodes_by_id[capability.id] = _build_capability_node(capability)
        edges.append(_build_edge("enables", template_id, capability.id, capability.description))


def _build_capability_node(capability: TemplateCapability) -> Dict[str, object]:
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
        },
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
        "meta": {"projection_origin": "capability_lattice"},
    }
    if description:
        edge["description"] = description
    return edge


def _current_timestamp() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
