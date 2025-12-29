# Source-Tree Projection Hint Path Guardrail

- Category: Projections / Source-tree / Guardrails
- Depends on: docs/tasks/open/source_tree_no_tunneling_enforcement.md
- Enables: safe carrier serialization under untrusted projection hints

## Motivation

Projection hints can carry absolute or escaping paths. The carrier currently
accepts these verbatim, which can write outside the workspace during
materialization.

## Goal

Reject or sanitize absolute and escaping projection-hint paths during carrier
serialization, emitting a diagnostic or sentinel and falling back to safe
materialization locations.

## Deliverables

- Path validation for `meta.projection_hints.path` in carrier materialization.
- Diagnostics/sentinels when a path is absolute or escapes the workspace.
- Tests covering absolute paths and parent traversal.

## Acceptance criteria

- Absolute or escaping projection-hint paths never write outside the carrier.
- A diagnostic or sentinel is emitted when a path is rejected.
- Relative workspace-scoped paths continue to materialize correctly.

## Non-goals

- No changes to canonical serialization bytes.
- No new projection types or node kinds.

## Closure

- Status: closed
- Closed on: 2025-01-14
