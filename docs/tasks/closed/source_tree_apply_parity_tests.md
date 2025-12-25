# Source-Tree: Apply Parity Negative Tests

- Category: testing / projection
- Purpose: prevent semantic drift between tool and porcelain apply paths
- Horizon: source-tree projection alignment
- Outputs: parity tests for semantic equivalence
- Success signal: tool and porcelain apply yield identical semantic output

## Goal

Add tests that assert applying the same source-tree change via the tool and via
porcelain yields identical semantic output, allowing only explicitly permitted
metadata deltas.

## Deliverables

- Test fixture that applies the same change through both front-ends.
- Comparison logic that normalizes permitted metadata differences.
- Failure signal if semantic output diverges.

## Scope

- Tests under `tests/` and/or `features/`
- Tool and porcelain entry points

## Non-Goals

- No behavioral changes in source-tree projection.
- No weakening of existing parity tests.
- No new metadata fields beyond permitted deltas.

## Acceptance Criteria

- A negative test fails if tool vs porcelain semantic output diverges.
- Only explicitly permitted metadata differences are allowed.
-

## Lifecycle

- state: closed
- progress: 2025-12-24 - added parity test for tool vs porcelain apply output
