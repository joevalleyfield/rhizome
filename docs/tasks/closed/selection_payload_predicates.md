# Selection Payload Predicates

- Category: planning / schema
- Purpose: add payload predicate syntax for tree selections without payload
  traversal
- Horizon: selection surface grammar extension
- Outputs: selector grammar notes and tests for payload predicates
- Success signal: payload predicates are explicit, opaque, and invariant-safe

## Goal

Extend selection syntax to allow payload predicates (substring or regex) that
match a node’s payload atomically while preserving opacity and traversal
invariants.

## Deliverables

- Selector grammar and surface contract update for payload predicates.
- Tests covering substring and regex payload predicates.
- CLI docs updated with examples and explicit predicate gate notes.

## Exit Criteria

- Payload predicates apply only to the node’s own payload.
- Selection never descends into payloads or exposes internal structure.
- Explicit predicate gate remains visible in syntax.

## Scope

- Syntax forms such as:
  - `//*[content ~= "..."]`
  - `//codeblock[content ~= /.../]`
- Payload treated as a single string value.

## Constraints / Invariants

- Payloads are opaque traversal boundaries.
- Predicate matching is atomic; no structure exposure.
- No capture-group semantics or structural awareness.

## Anchors

- origin: docs/selection.md
- path: schema/selection.md
- path: schema/selection_surface_contracts.md

## Dependencies / Enables

- depends_on: docs/tasks/open/selection_surface_prefix.md
- enables: docs/tasks/follow-on/item_level_framed_prompt.md

## Lifecycle

- state: closed
- progress: 2025-12-22 - task opened
  - 2025-12-22 - implemented content predicate syntax, docs, and tests
