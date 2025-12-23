# AST Projection (Ephemeral Editing Surface)

- Category: Projections / Editing
- Depends on: lsp_projection.md, semantic_chunking_pipeline.md
- Enables: `docs/tasks/closed/split_join_provenance.md`,
  llm_lsp_coherence_boundary.md

## Goal

Provide an AST-based editing surface as an ephemeral projection (no persistent
AST nodes) that routes structural edits into deterministic chunk mutation
events.

## Deliverables

- Ephemeral projection contract: scope, lifetime, and alignment with
  chunk/definition/instance ontology boundaries.
- Declarative event surface for the projection.
- Non-goals that keep the projection non-sticky.
- Acceptance criterion describing the capability boundary.

## Non-goals

The AST projection:

- does not mutate canonical state.
- does not establish provenance.
- does not persist edits.
- does not define execution semantics.
- does not replace source-tree or chunk projections.

## Event surface (declarative)

If the projection existed, it would consume or emit:

- `chunk_created`: emit structural chunk spans derived from AST edits.
- `chunk_replaced`: emit updates when an AST edit rewrites an existing span.
- `selection_changed`: consume selection context for the focused AST node.
- `projection_refreshed`: consume projection refresh requests for re-synchrony.

## Acceptance

Given a source document with an identifiable AST node, the AST projection must
allow selecting and editing that node without persisting AST state.

## Open questions

- How to reconcile AST spans with LSP document symbols when they conflict?
- Which languages are in initial scope for AST-backed projections?

## Status

This task defines a visionary invariant rather than an immediately actionable
capability. It exists to reserve architectural space for structural editing,
prevent accidental canonization of AST state, and guide future implementations
when structural intent becomes necessary. No implementation is expected until a
motivating refactor, agent failure, or editor affordance demands it.
