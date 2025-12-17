# Notebook Import Provenance Enforcement

- Category: refactor / enforcement
- Purpose: Ensure notebook bridge imports emit via porcelain apply with
  provenance and no parallel persistence.
- Scope: Notebook import path only (bridge + porcelain admission).
- Success signal: Notebook imports carry provenance, route through apply/batch,
  and avoid any direct persistence outside the source-tree projection.

## Goal

Enforce that notebook-derived events enter Rhizome solely through the porcelain
apply path with provenance stamps; no direct append or parallel persistence.

## Deliverables

- Provenance/assertion added for notebook imports proving porcelain admission
  (tests or sentinel).
- Documentation note (if needed) capturing the enforced admission path.

## Exit Criteria

- Notebook bridge imports emit through porcelain apply with provenance; no
  direct append or side persistence observed in tests/fixtures.

## Threading (registry and graph fields)

- file_id: notebook_import_provenance_enforcement
- human_title: Notebook Import Provenance Enforcement
- origin: docs/tasks/open/projection_alignment_demotion.md
- path: docs/tasks/open/notebook_import_provenance_enforcement.md
- section: n/a
- depends_on: none
- enables: none
- capabilities: projection_alignment
- state: open
