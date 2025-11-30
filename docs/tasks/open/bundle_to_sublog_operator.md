# Bundle → Sublog Operator (“blame slice”)

## Purpose

Define and document the **bundle→sublog operator**, the mechanism that turns a bundle’s semantic content into the minimal event sublog that produced it. This is the Rhizome equivalent of **git blame**: projecting *what exists now* back onto the *events that caused it*.

This operator completes the loop we clarified while resolving the semantic tension between **bundles** (snapshots of structured content) and **sublogs** (their causal histories). The mental model snapped into place when we recognized that the operation is “semantic content becoming events” — a structural diff-like contraction from a present-state slice back to the event history that generated it.

## Name

**blame slice**  
Short form: `blame-slice`  
Internal: `bundle_to_sublog` (library)  
CLI: `rhizome.tools.bundle sublog` already implements the mechanism; this task formalizes the naming, contract, and documentation.

Rationale:  
- It *isn’t* full blame (no per-field provenance).  
- It *is* a slice of the event log filtered by the projection of a bundle.  
- “Slice” fits Rhizome terminology; “blame” carries the correct connotation of causal narrowing from present structure back to its origin events.

## What the Operator Does

- Given a bundle (nodes + edges + projection hints), determine the authoritative set of events that materialized that structure.
- Filter the global event log down to:
  - creation/update events for nodes in the bundle,
  - creation/deletion events for edges connecting those nodes,
  - metadata-bearing events needed to preserve UUID identity and projection hints.
- Preserve order and hash-chain constraints.
- Produce a sublog that is replayable in isolation to reconstruct exactly the bundle slice.

## Deliverables

- **Spec doc:** `schema/bundle-sublog.md`
  - Inputs: bundle, full log.  
  - Outputs: ordered sublog + invariants.  
  - Guarantees: determinism, closure under replay, no leakage of off-bundle state.
- **Implementation doc:** extend `docs/authoring-loop.md` with a section describing blame slices as the “subgraph → sublog” contraction.
- **Library update:** consolidate logic under `rhizome.bundles.bundle_to_sublog` (currently split across helpers).
- **CLI doc:** annotate `rhizome.tools.bundle sublog` with the “blame slice” terminology, examples, and replay guarantees.
- **Tests:**
  - pytest: golden bundles → golden sublogs, replay equivalence, hash-chain preservation.
  - behave: bundle extraction scenario demonstrating a round-trip using only the slice.

## Acceptance Criteria

- Codified naming (“blame slice”) appears in schema + docs + porcelain help.  
- Sublog extraction is deterministic across reorderings of the input bundle.  
- Replaying the blame slice reconstructs exactly the bundle’s graph slice.  
- CI green (pytest + behave + markdownlint).

## Notes

This task exists because the architectural tension resolved cleanly only after we reframed the operator: **bundles aren’t just passive snapshots; they’re semantic surfaces that admit a canonical contraction back into event form.** Once we saw the analogy to git blame, the terminology stopped fighting us. The “blame slice” name marks that clarity and anchors the contract going forward.