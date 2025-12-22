# Workspace Init and Root Semantics

- Category: ingestion / tooling
- Purpose: define workspace initialization and root marker semantics
- Horizon: workspace bootstrap and jurisdiction rules
- Outputs: init spec, root marker rules, and phased migration notes
- Success signal: init creates the expected markers and root detection is clear

## Goal

Define how `rhizome init` establishes a workspace, including the canonical root
marker, and document the interim detection rules needed during rollout.

## Deliverables

- Documented `rhizome init` behavior and rationale.
- Clear definition of the canonical workspace root marker.
- Phased plan for interim `.rhizome/` detection support.

## Exit Criteria

- `rhizome init` creates the canonical root marker.
- Root detection rules are explicit and documented.
- Interim `.rhizome/` detection is time-boxed with a removal plan.

## Scope

- Init semantics and workspace boundary detection.
- Jurisdiction rules and user-facing guidance.

## Constraints / Invariants

- Workspace root marker must be unambiguous.
- `.rhizome/` detection is the canonical path; legacy `.rhizome-root` remains
  temporarily recognized.

## Anchors

- path: src/rhizome/workspace/resolution.py
- path: ../rhizome-kb/bin/rhizome-init.sh

## Dependencies / Enables

- depends_on:
- enables: docs/tasks/follow-on/workspace_root_migration.md

## Lifecycle

- state: closed
- progress: 2025-12-22 - task opened
- progress: 2025-12-22 - init added; root marker moved to .rhizome/

## Outcome

- `rhizome init` now creates `.rhizome/` with README and manifest stubs.
- Root detection accepts `.rhizome/` with legacy `.rhizome-root` compatibility.
