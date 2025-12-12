# Task Identity Seeding & Validation

- Category: Identity / Artifact Hygiene
- Depends on: task_template_identity.md (closed), task_instance_projection.md
  (closed), task_graph_projection.md (closed), identity_visual_debugger.md
  (open), task_graph_publication_gate.md (open)
- Enables: strict identity debugger in CI, publication gate flip, projection
  determinism

## Goal

Deterministically seed and validate stable UUIDs (and projection/anchor
metadata) across task templates, task instances, and the task graph so
projections remain bijective and CI can run the identity debugger in strict
mode.

## Deliverables

- Deterministic UUID derivation for templates and instances (e.g.,
  `stable_uuid(namespace, file_id)`), codified in generators/projections.
- Template files and catalogs agree on UUIDs; projection fails on mismatch or
  missing UUIDs.
- Task instance files embed the template’s UUID; projection rejects
  missing/mismatched references.
- Task graph projection reuses the seeded UUIDs for nodes; rejects
  missing/mismatched identities.
- Projection metadata (anchors, projection_origin, schema_version) present and
  validated across surfaces.
- CI wiring: identity debugger runs with `--strict` and no leniency flags once
  seeding is complete.

## Exit Criteria

- All templates and task instances carry stable UUIDs matching deterministic
  derivation; task graph nodes mirror them.
- Projections abort on missing/mismatched UUIDs, anchors, or projection origins.
- Identity debugger passes in strict mode (no allow-missing flags) in CI/local
  checks.
- Documentation updated to describe the seeding/validation contract and how to
  regenerate artifacts.

## Notes / Next Steps

- Add UUID derivation to template and instance loaders/generators; prefer
  deriving from canonical `file_id`.
- Backfill missing UUIDs in the source Markdown/YAML where required by the
  schema; add validation that derivation matches embedded values.
- Update task graph generator to enforce UUID presence/match and
  projection_origin/anchor propagation.
- Flip `ci-local.sh` (and CI) to strict identity debugger once seeding is green;
  keep lenient path as temporary fallback only.
