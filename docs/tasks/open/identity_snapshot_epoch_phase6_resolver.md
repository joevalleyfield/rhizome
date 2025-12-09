# Identity Snapshot/Epoch Phase 6 — History Rewrite Resolver

- Category: Identity / Provenance
- Depends on: identity_snapshot_epoch_phase5_git_transport.md
- Enables: identity_snapshot_epoch_phase7_guardrails.md

## Goal

Support history thinning via rewrite manifests that map old snapshot IDs to new
ones, with a resolver used by provenance lookups.

## Deliverables

- Schema for rewrite manifests (`old_snapshot_id → new_snapshot_id` plus
  optional metadata).
- Resolver function `resolve_snapshot_id` handling direct, multi-hop, and
  missing mappings.
- Provenance integration: lookups use the resolver rather than assuming
  immutable snapshot IDs.
- Tests covering single-step, chained, and missing mappings.

## Exit Criteria

- Rewrite manifests can be applied without breaking references.
- Resolver exercised by provenance code paths.
- Tests guard against regressions in mapping behavior.
