# Tighten Projection CLI Contract

## Goal

Align the CLI’s conversation projection outputs with the canonical schema so
every structural and event-mode assertion is backed by executable tests. The
project should fail fast if the CLI drifts from schema guarantees such as node
typing, metadata expectations, edge ordering, or the presence of required fields.

## Scope

- Embed the rules from `schema/conversation-projection.md` directly into the
  projection feature tests (structural and event). Every invariant declared in
  the schema should be mirrored by an assertion that runs against both the CLI
  bundle and the API bundle.
- Cover both serialization modes: structural projections (no envelopes,
  annotated graph) and event projections (full event log). That means the
  Behave scenarios in `features/conversation_projection.feature` need assertions
  that read the CLI output, normalize UUIDs and ordering, and compare it against
  `rhizome.conversation.projection.project_transcript(...)` results.
- Ensure the step definitions in `features/steps/conversation_steps.py` provide
  reusable helpers for normalization, sorting (`metadata.projection.projection_order`),
  and metadata verification so both scenarios can share common logic.
- When invariants from the schema are missing in tests, add new assertions or
  data validation steps (e.g., verifying `annotation_type`, `metadata.role`,
  `semantic_type`, projection_type, etc.). Where necessary, add new fixtures or
  CLI output readers to amplify coverage.

## Acceptance

- CLI and API bundles are compared byte-for-byte after UUID stripping and
  sorting, signifying no structural drift.
- Both structural and event scenarios assert every schema-specified invariant,
  including per-node roles/types, edge semantic types, and metadata keys.
- Tests fail if the CLI output differs from the API projection in normalized form.
- Documentation (`docs/status.md` or a relevant roadmap entry) notes the tightened
  contract so reviewers know what to look for in future changes.
