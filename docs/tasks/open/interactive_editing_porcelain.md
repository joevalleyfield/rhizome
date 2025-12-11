# Interactive Editing Porcelain (TUI + Future Clients)

- Category: Porcelain / Projections
- Depends on: llm_lsp_coherence_boundary.md, split_join_provenance.md, lsp_projection.md
- Enables: notebook/editor embedding, provenance-rich editing flows

## Goal

Plan the porcelain layer that lets TUI (and later notebook/editor clients)
perform interactive edits via append-only events, reload projections on demand,
and stay aligned with BackboneGraph reducers and the bundle pipeline.

## Deliverables

- Minimal porcelain surface definition: event writer for edits (chunk
  mutation, split/join, annotations), projection reload hooks, recompute
  triggers.
- Editorial affordances enumerated: inline chunk edits, template-derived task
  creation, annotations, and projection refresh, bounded by chunk/definition/
  annotation ontology.
- Dependency notes tying porcelain behavior to stable chunk model, LSP/LLM
  boundary, and deterministic recompute path.
- Exit criteria for readiness to wire TUI and companion clients without adding
  new persistent node types.
