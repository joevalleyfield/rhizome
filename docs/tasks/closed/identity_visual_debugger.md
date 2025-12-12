# Category: Identity / Projection Debugger

## Goal

Provide a visual debugger that lets maintainers inspect template/instance
identities, UUID placeholders, and projection origins across artifacts to catch
drift, collisions, or missing anchors. Should surface provenance and schema
versions to validate bijection guarantees.

Depends on: task_template_identity.md, task_instance_projection.md,
task_graph_projection.md Enables: projection sanity checks, identity collision
detection, author confidence

## Deliverables

- Identity dashboard that ingests template catalog + task instances (and
  optionally task graph/lattice) to render:
  - Identity triples (`file_id`, `human_title`, `stable_uuid`) with projection
    origins.
  - Anchors and provenance fields to verify bijective mapping to canonical docs.
  - Collision/duplication warnings (e.g., same `file_id` or title across
    surfaces).
- Filters for open/closed templates and missing/placeholder UUIDs.
- Exportable report (JSON or markdown) summarizing detected issues.
- Regression tests using fixtures with intentional collisions/missing UUIDs to
  ensure warnings trigger deterministically.

## Approach

- Inputs: curated template catalog, task instances, and task graph/lattice
  projections.
- Checks: duplicate `file_id`/UUID/title, missing UUIDs, inconsistent anchors,
  stale schema versions, projection provenance drift.
- Outputs: TUI/CLI view plus JSON/markdown report suitable for CI; strict mode
  returns non-zero when issues exist; allowlist flags available while UUIDs and
  anchors are being seeded.
- Placement: CLI under `rhizome.tools.identity_debugger` (or similar) with
  deterministic sorting; optional TUI panel when ready.

## Exit Criteria

- Single command produces an interactive or report-style view highlighting
  collisions, missing UUIDs, anchor gaps, or schema drifts across
  templates/instances/graph.
- CI-friendly mode returns non-zero on identity health failures and emits a
  concise summary.
- Fixtures cover positive/negative cases (collisions, missing UUIDs, stale
  schema versions) to keep the signal deterministic.
- No artifact mutations during reporting; identity health stays read-only.

## Progress

- Identity triples are already embedded in template/instance summaries and
  propagate into task graph nodes.
- CLI prototype (`python -m rhizome.tools.identity_debugger`) loads template
  catalog, task graph, and instances; reports duplicate file_ids/UUIDs, missing
  UUIDs/anchors/schema versions, schema/projection origin drift; supports
  text/JSON, `--strict`, and leniency flags for missing UUIDs/anchors/schema
  versions/projection origins while seeding.
- `scripts/generate-task-artifacts.sh` produces the real corpus inputs (template
  catalog + graph + instances) consumed by the debugger.
- Wired `--strict` (no leniency flags) into `ci-local.sh` now that the test
  catalog/graph are seeded; keep lenient invocation as an opt-in debugging aid.
- Projection provenance: debugger reports drift across projection origins/paths
  and flags origins that are not reflected in anchor metadata.

## Outcome

- Identity debugger runs in `--strict` mode in `ci-local.sh` against the real
  corpus artifacts produced by `scripts/generate-task-artifacts.sh`; no issues
  reported on the current catalog/graph/instances.
- Projection provenance checks cover origin/path drift and anchors; duplicate
  file_id/UUID and missing anchors/UUIDs/schema versions are blocked.
