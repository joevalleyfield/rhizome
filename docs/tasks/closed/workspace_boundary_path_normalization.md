# Workspace Boundary Path Normalization

- Category: Enforcement / Workspace
- Depends on: (none)
- Enables: (none)

## Motivation

Boundary checks currently compare raw `Path` values for the workspace root. When
one side resolves to a relative path (ex: `.` from `nodes/`) and the other to an
absolute path (ex: `.rhizome/events/events.jsonl`), the strict equality check
fails even though both refer to the same boundary. Normalizing to absolute paths
fixes the mismatch but undermines portability and identity stability across
mount points. We need a principled approach that preserves boundary semantics
without anchoring to host-specific absolute paths.

## Goal

Define and implement a boundary-relative path normalization strategy that keeps
workspace comparisons stable, portable, and consistent across entrypoints.

## Status

Reframed as a consequence of higher-level affordances rather than a standalone
task. The underlying behavior now falls under:

- `docs/tasks/open/workspace_existence_gate_affordance.md`
- `docs/tasks/open/projection_scope_jurisdiction_affordance.md`

## Deliverables

- Documented boundary-relative normalization rules for workspace roots.
- Updated `resolve_workspace_context` (and/or callers) to apply those rules
  without introducing absolute path identity coupling.
- Audit of boundary equality checks that rely on raw `Path` comparison.
- Tests covering relative-vs-absolute resolution with the same boundary marker.
- Updated canonical docs if boundary semantics need clarification.

## Acceptance criteria

- Boundary comparisons succeed when both paths resolve to the same workspace
  root, regardless of caller path form (relative or absolute).
- No new absolute path coupling is introduced into identity-sensitive
  projections or event payloads.
- Refusal behavior remains deterministic and aligns with
  `schema/workspace-root.md`.

## Non-goals

- No changes to projection semantics beyond boundary resolution.
- No changes to event or snapshot identity logic unless required by the
  boundary-relative rule.

## Open questions

- Should the workspace root be represented as a marker-relative path token
  instead of a filesystem path?
- Which components must remain boundary-relative vs. absolute for safe I/O?
