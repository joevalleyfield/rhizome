# Porcelain Trust Boundary & Audit

- Category: Security / Provenance
- Depends on: identity_snapshot_epoch_plan.md (closed),
  semantic_chunking_arc.md, interactive_editing_porcelain.md
- Enables: multi-user porcelain scenarios, audit-ready event streams

## Goal

Define trust boundaries for porcelain event emission (TUI/CLI/editor), covering
authn/authz assumptions, audit requirements, and safeguards against untrusted or
malformed events entering append-only logs.

## Deliverables

- Threat model for porcelain event submission (local vs shared log) and
  corresponding authn/authz posture.
- Validation rules and rejection paths for malformed or unauthorized events
  before they enter the append-only stream; provenance metadata expectations.
- Audit/traceability requirements: who/what initiated events, linkages to
  SnapshotId/EpochId, retention expectations.
- Guidance for integrating with publication gates to prevent untrusted porcelain
  edits from polluting projections.
