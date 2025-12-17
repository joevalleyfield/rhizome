# Conversation Import Provenance Enforcement

- Category: refactor / enforcement
- Purpose: Ensure conversation transcript imports emit via porcelain apply with
  provenance and no parallel persistence.
- Scope: Conversation projection import path only.
- Success signal: Transcript imports carry provenance, route through apply/batch,
  and avoid direct persistence outside the source-tree projection.

## Outcome

- Added CLI-level test (`tests/tools/test_conversation_bundle.py`) asserting the
  conversation bundle tool calls `apply_batch` in events mode with provenance
  (`tool`, `version`, actor) and no preview/parallel persistence.

## Exit Criteria

- Conversation transcript imports emit through porcelain apply with provenance;
  no direct append or side persistence observed in tests/fixtures. **Met.**

## Threading (registry and graph fields)

- file_id: conversation_import_provenance_enforcement
- human_title: Conversation Import Provenance Enforcement
- origin: docs/tasks/open/projection_alignment_demotion.md
- path: docs/tasks/closed/conversation_import_provenance_enforcement.md
- section: n/a
- depends_on: none
- enables: none
- capabilities: projection_alignment
- state: closed
