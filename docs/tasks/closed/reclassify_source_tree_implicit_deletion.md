# Reclassify Source-Tree Implicit Deletion

- Category: docs / audit
- Purpose: classify current source-tree omission deletion as semantic debt
- Horizon: Tier-2 normalization
- Outputs: explicit inventory of implicit deletion sites
- Success signal: implicit deletion is documented as a single debt item

## Goal

Explicitly classify current source-tree behavior as implicit deletion via
omission (P) and document where it appears.

## Scope

Identify and annotate the following as implicit deletion via omission (P → ΔO
without lift(δ)):

- `schema/source-tree-projection.md`
- `src/rhizome/projection/source_tree.py`
- `tests/projection/test_source_tree_projection.py`
- findings in `tmp/terminology_report.md`

## Non-Goals

- No behavior change.
- No test updates.
- No replacement semantics.

## Outcome

A single, named semantic debt item instead of scattered assumptions.

## Lifecycle

- state: closed
- progress: 2025-12-23 - task opened
- progress: 2025-12-23 - documented source-tree omission deletion as semantic
  debt
