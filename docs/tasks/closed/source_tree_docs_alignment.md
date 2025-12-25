# Source-Tree: Align Docs with Enforcement Decisions

- Category: docs / projection
- Purpose: document removal of legacy fallback, orphan diagnostics, and strict
  jurisdiction boundaries
- Horizon: source-tree projection alignment
- Outputs: updated schema/docs references
- Success signal: docs match enforced behavior without ambiguity

## Goal

Update documentation to reflect the removal of legacy `*.yaml` fallback,
diagnostic-only handling of orphan content, and strict workspace boundary
enforcement for all source-tree operations.

## Deliverables

- `schema/source-tree-projection.md` updated for no legacy fallback and orphan
  diagnostics (no node creation).
- Documentation of strict workspace boundary enforcement for source-tree
  operations (schema or docs as appropriate).
- Removal of any wording that implies legacy fallback or permissive boundaries.

## Scope

- `schema/source-tree-projection.md`
- `schema/source_tree_conveyance.md` (if boundary language belongs here)
- CLI/porcelain docs referencing source-tree projection behavior

## Non-Goals

- No policy changes beyond reflecting decided behavior.
- No changes to unrelated projection documentation.

## Acceptance Criteria

- Docs describe no legacy fallback, diagnostics-only orphan handling, and strict
  jurisdiction enforcement.
- Doc language is consistent with A1–A5 and current enforcement behavior.
-

## Lifecycle

- state: closed
- progress: 2025-12-24 - aligned source-tree schema with enforcement decisions
