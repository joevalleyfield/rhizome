# Command Surface Consolidation

- Category: docs / tooling
- Purpose: consolidate and streamline the CLI command surface
- Horizon: porcelain command organization
- Outputs: command taxonomy notes and consolidation plan
- Success signal: command surface is easier to navigate and document

## Goal

Define a consolidation plan for the Rhizome command surface so related commands
are grouped, discoverable, and consistent.

## Deliverables

- Command taxonomy or map covering import, selection, and export flows.
- Consolidation plan with proposed aliases or subcommands.
- Notes on how help output and completion scripts should reflect the plan.

## Exit Criteria

- Clear consolidation targets and rationale.
- No changes to command behavior without explicit tasking.

## Scope

- CLI structure, help output, and completion surfaces.

## Constraints / Invariants

- Planning only; no behavioral changes in this task.

## Anchors

- path: README.md
- path: src/rhizome/porcelain/cli.py

## Dependencies / Enables

- depends_on: docs/tasks/open/conversation_import_discoverability.md
- enables:

## Lifecycle

- state: pending
- progress: 2025-12-22 - task opened
