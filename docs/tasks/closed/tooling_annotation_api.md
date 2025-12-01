# Tooling-Level Annotation API — Completed

## Goal

Provide a minimal API surface so CLI / porcelain / external tools can attach
annotations to nodes without coupling to internal reducer state.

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

## Implementation Plan

- [x] Define CLI surface in `src/rhizome/cli/annotation.py`: create the
      `append-annotation` command, parse node id/type plus annotation payload,
      and return clear errors for invalid targets.
- [x] Add an internal helper to emit annotation events: keep reducer-agnostic
      validation, ensure deterministic rejection, and support
      definition/instance/annotation targets.
- [x] Document the command under `docs/cli/`: usage, arguments, examples, and
      error behaviors.
- [x] Add unit coverage in `tests/cli/annotation/`: happy path, invalid body
      rejection, and payload serialization.
- [x] Wire into the porcelain dispatcher so `append-annotation` is discoverable
      and testable end-to-end.
- [x] Add Behave feature coverage: CLI invocation succeeds and surfaces
      attachment in the event log.

## Outcome

- Implemented `append-annotation` porcelain command with validated helper stack
  in `src/rhizome/cli/annotation.py` and wired into
  `src/rhizome/porcelain/cli.py`.
- Added CLI reference at `docs/cli/append-annotation.md` plus
  README/contract/demo updates so the command is discoverable.
- Covered happy-path and rejection cases with unit tests
  (`tests/cli/annotation/`) and a Behave scenario
  (`features/annotation_cli.feature`) verifying log output.
