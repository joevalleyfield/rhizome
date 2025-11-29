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

## Implementation Plan
1) Define CLI surface in `src/rhizome/cli/annotation.py`: create the `append-annotation` command, parse node id/type plus annotation payload, and return clear errors for invalid targets.  
2) Add an internal helper to emit annotation events: keep reducer-agnostic validation, ensure deterministic rejection, and support definition vs instance node categories.  
3) Document the command under `docs/cli/`: usage, arguments, examples, and error behaviors.  
4) Add unit coverage in `tests/cli/annotation/`: happy path for both node categories, invalid attachments, and serialization of payloads.  
5) Wire into any existing CLI entry point or dispatcher so `append-annotation` is discoverable and testable end-to-end.  
6) Add Behave feature coverage (when CLI surface stabilizes): CLI invocation succeeds on definition and instance nodes and deterministically rejects invalid attachments.
