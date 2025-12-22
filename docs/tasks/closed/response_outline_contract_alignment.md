# Response Outline Contract Alignment

- Category: refactor / alignment
- Scope: response-outline projection, selection surface outputs, prompt framing
  tests
- Invariants: tree pathing; node is expanded or opaque (never both); opacity is
  a hard traversal boundary
- Risks: drift between documented contracts and behavior; selection outputs
  mismatch expected shapes
- Success signal: implementation and tests match the tree/opacity contract

## Goal

Align response-outline implementation and tests with the updated tree-based
surface contracts and opacity invariant.

## Deliverables

- Implementation updates for response-outline projection and selection outputs
  to match the tree node contract.
- Tests updated or added to validate tree pathing, node kinds, and opacity
  traversal boundaries.
- Prompt framing fixtures reflect section-scoped subtrees without item/item_type
  assumptions.

## Exit Criteria

- Selection output schema matches node kinds and path/payload semantics.
- Traversals respect opacity boundaries and ordered child semantics.
- Response-outline projection exposes sections/headings/content nodes as
  described in the contract.
- Tests cover descendant traversal and opaque node boundaries.

## Constraints / Invariants

- Preserve explicit semantic predicate gate behavior.
- Keep behavior deterministic and projection-defined.

## Anchors

- origin: ../rhizome_instruct/response_outline_revision.txt
- path: schema/selection_surface_contracts.md
- path: docs/selection.md

## Dependencies / Enables

- depends_on: docs/tasks/closed/response_outline_surface_revision.md
- enables: docs/tasks/follow-on/item_level_framed_prompt.md

## Lifecycle

- state: closed
- progress: 2025-12-22 - task opened
- progress: 2025-12-22 - aligned projection, selection output, and tests to
  tree/opacity contract
