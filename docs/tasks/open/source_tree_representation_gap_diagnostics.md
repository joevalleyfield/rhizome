# Source-Tree Representation Gap Diagnostics

- Category: Projections / Diagnostics
- Depends on:
  - docs/design/source_tree_fallback_representation.md
  - docs/design/source_tree_affordance_contract.md
- Enables: explicit visibility of materialization gaps

## Motivation

If a node’s payload cannot be materialized in a native content file, the gap
must be explicit rather than silently retyped into annotations or hidden inside
metadata.

## Goal

Provide diagnostics that make representation gaps visible without altering node
kind or suppressing membership.

## Deliverables

- Define a diagnostic signal for nodes whose payloads cannot yet be
  materialized natively.
- Ensure diagnostics do not replace or retype the node.
- Surface diagnostics in source-tree planning/materialization output.

## Acceptance Criteria

- Gaps are surfaced explicitly when native materialization is missing.
- Node kind remains unchanged in all cases.

## Non-Goals

- No fallback serialization schemes beyond the existing stub.
- No changes to lift rules or event semantics.
