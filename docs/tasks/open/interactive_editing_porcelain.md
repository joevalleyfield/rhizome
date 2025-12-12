# Interactive Editing Porcelain (TUI + Future Clients)

- Category: Porcelain / Projections
- Depends on: llm_lsp_coherence_boundary.md, `docs/tasks/closed/split_join_provenance.md`,
  lsp_projection.md, semantic_chunking_arc.md
- Enables: tui_porcelain_client.md, notebook/editor embedding, provenance-rich
  editing flows

## Goal

Plan the cross-porcelain editing contract (shared surface for TUI, notebook, and
editor clients) so interactive edits go through append-only events, reload
projections on demand, and stay aligned with BackboneGraph reducers and the
bundle pipeline.

## Deliverables

- Minimal shared porcelain surface definition: event writer for edits (chunk
  mutation, split/join, annotations), projection reload hooks, recompute
  triggers.
- Editorial affordances enumerated: inline chunk edits, template-derived task
  creation, annotations, projection refresh—bounded by chunk/definition/
  annotation ontology.
- Dependency notes tying porcelain behavior to stable chunk model, LSP/LLM
  boundary, and deterministic recompute path; clarify this is the contract all
  clients implement.
- Exit criteria for readiness to wire TUI (see tui_porcelain_client.md) and
  companion clients without adding new persistent node types.
