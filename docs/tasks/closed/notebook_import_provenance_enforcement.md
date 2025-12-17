# Notebook Import Provenance Enforcement

- Category: refactor / enforcement
- Purpose: Ensure notebook bridge imports emit via porcelain apply with
  provenance and no parallel persistence.
- Scope: Notebook import path only (bridge + porcelain admission).
- Success signal: Notebook imports carry provenance, route through apply/batch,
  and avoid any direct persistence outside the source-tree projection.

## Outcome

- Added tool-level test (`tests/tools/test_notebook_bridge.py`) asserting the
  notebook bridge routes events through `apply_batch`, stamps provenance
  (`tool`, `version`, actor), and never bypasses porcelain admission.

## Exit Criteria

- Notebook bridge imports emit through porcelain apply with provenance; no
  direct append or side persistence observed in tests/fixtures. **Met.**

## Threading (registry and graph fields)

- file_id: notebook_import_provenance_enforcement
- human_title: Notebook Import Provenance Enforcement
- origin: docs/tasks/open/projection_alignment_demotion.md
- path: docs/tasks/closed/notebook_import_provenance_enforcement.md
- section: n/a
- depends_on: none
- enables: none
- capabilities: projection_alignment
- state: closed
