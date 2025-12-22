# Response Outline Surface Contracts Revision

- Category: docs / schema
- Scope: response-outline projection, selection surface contracts, prompt
  framing notes
- Invariants: response-outline is a rooted tree; nodes are expanded or opaque,
  never both; selection is structural-first with explicit semantic gate
- Risks: docs diverge from implementation if not updated with contract changes
- Success signal: surface docs describe tree pathing, opacity boundary, and
  traversal without item/item_type language

## Goal

Rewrite response-outline and selection surface documentation to match the
section/heading tree model and the expansion/opacity invariant.

## Deliverables

- Updated response-outline surface contracts in
  `schema/selection_surface_contracts.md`.
- Updated user-facing selection docs in `docs/selection.md`.
- Notes in the task capturing any follow-up gaps or TODOs.

## Exit Criteria

- Response-outline described as a navigable tree with section-based hierarchy.
- Every node is documented as either expanded or opaque (never both).
- No remaining references to item/item_type in the updated docs.
- Selection traversal is described in ordered-child terms with opacity as a hard
  boundary.

## Constraints / Invariants

- Preserve structural-first selection semantics and explicit semantic gate.
- Keep changes limited to documentation and contracts.

## Anchors

- origin: ../rhizome_instruct/response_outline_revision.txt
- path: schema/selection_surface_contracts.md
- path: docs/selection.md

## Dependencies / Enables

- depends_on: docs/tasks/closed/response_outline_tree_structure.md
- depends_on: docs/tasks/closed/selection_surface_schema_contracts.md
- depends_on: docs/tasks/closed/selection_semantic_predicate_gate.md
- enables: docs/tasks/follow-on/item_level_framed_prompt.md

## Lifecycle

- state: closed
- progress: 2025-12-22 - task opened
- progress: 2025-12-22 - updated response-outline contracts and selection docs
  to match tree/opacity model

## Notes

- TODO: Align response-outline projection and selection output with the tree
  node contract documented here.
