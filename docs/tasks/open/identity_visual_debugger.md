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

## Exit Criteria

Running a single command produces an interactive or report-style view that
highlights identity health (collisions, missing UUIDs, anchor gaps) across
templates/instances/graph without mutating artifacts.

## Progress

- Identity triples are already embedded in template/instance summaries and
  propagate into task graph nodes; debugging/report surfaces remain to be built.
