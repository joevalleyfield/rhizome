# Ephemeral Editing Lenses

- Category: planning / arc
- Purpose: Develop non-canonical projections as transient editing lenses
  emitting events through porcelain without persistence or identity authority.
- Intent: Improve AST/LSP/notebook/LLM lenses strictly as ephemeral surfaces
  that do not persist or mint identities.
- Scope: Ephemeral lenses only; no canonical projection changes.

## Goal

Shape AST/LSP/notebook/LLM and related lenses as transient editing surfaces that
emit events via porcelain, with no persistence or identity authority.

## Ephemeral lens invariants (declarative)

- Transient lenses only: no independent persistence, storage, or canonical
  state.
- Event admission routes through porcelain apply with provenance
  (actor/tool/version); no direct writes or append paths.
- No identity minting or projection hints outside source-tree metadata.
- Round-trips are replayable from source-tree state; lenses leave no durable
  artifacts.

## Current status (reference examples)

- Notebook bridge: deterministic event emission; fenced through porcelain apply
  with provenance/actor; no persistence.
- Conversation transcript import: deterministic events; fenced through porcelain
  apply with provenance/actor; no persistence.
- Future AST/LSP/LLM lenses must inherit the same invariants before landing.

## Deliverables

- Ephemeral lens obligation tracked; implementation tasks to be filed
  separately.

## Outcome

- Ephemeral lens invariants codified: no persistence, porcelain apply with
  provenance, no identity minting or projection hints outside source-tree
  metadata, replayable from source-tree state.
- Notebook bridge and conversation imports confirmed compliant under these
  invariants; future AST/LSP/LLM lenses must inherit them.

## Exit Criteria

- Lenses comply with ephemeral/no-persistence/no-identity authority rules and
  emit via porcelain; this arc closes.

## Threading (registry and graph fields)

- file_id: ephemeral_editing_lenses
- human_title: Ephemeral Editing Lenses
- origin: docs/tasks/open/source_tree_projection_canonicalization.md
- path: docs/tasks/closed/ephemeral_editing_lenses.md
- section: n/a
- depends_on: none
- enables: none
- capabilities: ephemeral_lens_alignment
- state: closed
