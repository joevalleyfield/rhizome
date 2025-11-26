# Tooling-Level Annotation API — Task

## Goal
Provide a minimal API surface so CLI / porcelain / external tools can attach annotations to nodes without coupling to internal reducer state.

## Scope
- `append-annotation` CLI command.
- Argument vocabulary for attaching annotation types.
- Internal convenience wrapper for creating annotation events.
- Reject invalid attachment attempts deterministically.
- Cover both definition-nodes and instance-nodes.

## Artifacts
- `src/rhizome/cli/annotation.py`
- CLI reference updates under `docs/cli/`
- Unit tests under `tests/cli/annotation/`

## Acceptance
Tools can add annotations reliably without requiring reducer knowledge.