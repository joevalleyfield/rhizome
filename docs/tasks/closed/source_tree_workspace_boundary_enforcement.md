# Source-Tree: Enforce Workspace Boundaries Everywhere

- Category: projection / enforcement
- Purpose: ensure strict workspace jurisdiction for all source-tree operations
- Horizon: source-tree projection alignment
- Outputs: boundary checks + tests across read/plan/apply
- Success signal: no source-tree operation works outside workspace root

## Goal

Enforce strict workspace boundary checks for all source-tree operations,
including read-only operations, planning/diff paths, and apply paths.

## Deliverables

- Boundary enforcement across all source-tree commands.
- Tests covering read-only, plan/diff, and apply paths.
- Clear refusal messaging for out-of-jurisdiction paths.

## Scope

- `src/rhizome/tools/source_tree.py`
- `src/rhizome/porcelain/cli.py`
- Tests for boundary behavior

## Non-Goals

- No relaxation or bypass via implicit defaults.
- No changes to workspace root detection logic.

## Acceptance Criteria

- All source-tree commands refuse out-of-workspace paths.
- Tests cover read-only, plan/diff, and apply scenarios.
-

## Lifecycle

- state: closed
- progress: 2025-12-24 - enforced boundary checks and added porcelain refusal
  test
