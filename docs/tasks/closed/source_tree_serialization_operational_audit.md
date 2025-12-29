# Source-Tree Serialization Contract Operational Audit

- Category: Planning / Projections / Source-tree
- Depends on: docs/design/source_tree_serialization_contract.md
- Enables: source-tree contract enforcement tasks

## Motivation

We have a stable source-tree serialization contract. The next step is to make
its enforcement points explicit so implementation work is focused and ordered.

## Goal

Produce a concise audit that maps each contract obligation to concrete
enforcement surfaces (schemas, projection planner, materialization, lift),
identifies gaps, and outputs a short, ordered implementation plan.

## Deliverables

- A contract-to-enforcement crosswalk document:
  - `docs/design/source_tree_serialization_operational_xwalk.md`
- A gap list tagged by severity (violation vs. partial vs. missing).
- A short, ordered set of implementation tasks with scoped affordances.

## Acceptance criteria

- Every obligation in `docs/design/source_tree_serialization_contract.md` is
  mapped to at least one concrete enforcement point or flagged as missing.
- Gaps are categorized and tied to a follow-up task or explicit deferral.
- The resulting plan is ordered and immediately executable without reopening
  design questions.

## Progress

- Crosswalk drafted:
  `docs/design/source_tree_serialization_operational_xwalk.md`
- Follow-up tasks filed:
  - `docs/tasks/open/source_tree_native_payload_serialization.md`
  - `docs/tasks/open/source_tree_nonrepresentability_sentinel.md`
  - `docs/tasks/open/source_tree_no_tunneling_enforcement.md`

## Closure

- Status: closed
- Closed on: 2025-01-14

## Non-goals

- No code changes or schema edits in this task.
- No new projections, node kinds, or serialization formats.
