# Source-Tree: Establish Single Apply Engine Seam

- Category: tooling / projection
- Purpose: create a shared apply module boundary for source-tree projection
- Horizon: source-tree projection alignment
- Outputs: shared apply seam, tool + porcelain wiring
- Success signal: both front-ends route through the same apply entry point

## Goal

Establish a single semantic apply engine seam for source-tree projection. Both
the tool and porcelain front-ends must call the same shared apply entry point.
No refactor beyond creating the seam is required.

## Deliverables

- Shared apply module boundary (new module or extracted function).
- `rhizome.tools.source_tree` uses the shared apply entry point.
- Porcelain `projection source-tree --apply` uses the same entry point.

## Scope

- `src/rhizome/tools/source_tree.py`
- `src/rhizome/porcelain/cli.py`
- Shared module location (new or existing)

## Non-Goals

- No semantic behavior changes beyond the seam.
- No consolidation of unrelated projection logic.
- No changes to event planning.

## Acceptance Criteria

- Both apply paths call the same shared apply entry point.
- Existing behaviors remain unchanged aside from shared plumbing.
- Tests continue to pass without new behavioral assumptions.
-

## Lifecycle

- state: closed
- progress: 2025-12-24 - introduced shared apply entry point and wired tool +
  porcelain
