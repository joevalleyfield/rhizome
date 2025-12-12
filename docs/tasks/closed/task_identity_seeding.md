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

## Progress

- Added deterministic `stable_uuid(file_id)` derivation for templates, instances
  (template links), and task graph/capability lattice projections with
  validation that raises on mismatch or missing UUIDs.
- Regenerated task template catalog and task graph artifacts with seeded UUIDs;
  `ci-local.sh` now runs the identity debugger in `--strict` mode by default.
- Ran strict identity debugger against the full `docs/tasks` corpus (catalog +
  graph + generated instances); no issues reported, ready for publication gate
  flip once wired into CI for real artifacts.

## Notes / Next Steps

- Backfill explicit UUID hints in authored Markdown/YAML where helpful for
  reviewers, ensuring they match derived values.
- Keep UUID derivation documented alongside the publication gate so regenerated
  artifacts remain bijective with their sources.
- Enforce seeded UUIDs when the publication gate flips on real task docs (not
  just the test catalog) and remove any remaining leniency flags in downstream
  pipelines.

## Outcome

- Deterministic UUID seeding and validation landed across templates, instances,
  task graph, and capability lattice projections with strict checks.
- Real corpus artifacts regenerated and validated by the identity debugger
  (strict) via `ci-local.sh`; no identity gaps detected.
