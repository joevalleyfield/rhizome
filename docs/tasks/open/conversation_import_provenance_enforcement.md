# Conversation Import Provenance Enforcement

- Category: refactor / enforcement
- Purpose: Ensure conversation transcript imports emit via porcelain apply with
- provenance and no parallel persistence.
- Scope: Conversation projection import path only.
- Success signal: Transcript imports carry provenance, route through
- apply/batch, and avoid direct persistence outside the source-tree projection.

## Goal

Enforce that conversation-derived events enter Rhizome solely through the
porcelain apply path with provenance stamps; no direct append or parallel
persistence.

## Deliverables

- Provenance/assertion added for conversation transcript imports proving
  porcelain admission (tests or sentinel).
- Documentation note (if needed) capturing the enforced admission path.

## Exit Criteria

- Conversation transcript imports emit through porcelain apply with provenance;
- no direct append or side persistence observed in tests/fixtures.

## Threading (registry and graph fields)

- file_id: conversation_import_provenance_enforcement
- human_title: Conversation Import Provenance Enforcement
- origin: docs/tasks/open/projection_alignment_demotion.md
- path: docs/tasks/open/conversation_import_provenance_enforcement.md
- section: n/a
- depends_on: none
- enables: none
- capabilities: projection_alignment
- state: open
