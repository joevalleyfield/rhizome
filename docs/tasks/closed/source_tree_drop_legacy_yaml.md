# Source-Tree: Drop Legacy Single-File YAML Support

- Category: projection / enforcement
- Purpose: remove legacy `*.yaml` fallback so source-tree requires paired
  `*.meta.yaml` + content files
- Horizon: source-tree projection alignment
- Outputs: fallback removal, refusal behavior, tests
- Success signal: single-file YAML nodes are refused without conversion

## Goal

Eliminate the legacy single-file YAML fallback from the source-tree projection.
The projection must refuse to plan or apply when only single-file YAML nodes are
present, with a clear error message.

## Deliverables

- Removal of `*.yaml` fallback path in the projection planner.
- Refusal behavior when only single-file YAML nodes exist (no conversion or
  retention).
- Tests covering refusal.

## Scope

- `src/rhizome/projection/source_tree.py`
- CLI surfaces that trigger planning/apply for source-tree projection
- Tests for refusal behavior

## Non-Goals

- No conversion or migration path.
- No diagnostic events for legacy YAML.
- No changes to unrelated projections.

## Acceptance Criteria

- Planning fails with a clear refusal when only single-file YAML nodes exist.
- Paired `*.meta.yaml` + content workflows are unchanged.
- Tests assert refusal behavior without adding new event types.
-

## Lifecycle

- state: closed
- progress: 2025-12-24 - legacy single-file YAML fallback removed; refusal
  behavior and tests added
