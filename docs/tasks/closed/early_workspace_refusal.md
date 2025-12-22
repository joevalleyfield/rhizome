# Early Workspace Refusal Ordering

- Category: ingestion / behavior
- Purpose: enforce workspace resolution before parsing in event mode
- Horizon: CLI and ingestion flow
- Outputs: ordering fix, diagnostics, and tests
- Success signal: missing root marker is reported before parsing begins

## Goal

Ensure workspace resolution happens before parsing in event mode, with clear
diagnostics that identify the missing marker and the path checked.

## Deliverables

- Event-mode flow updated to resolve workspace before parsing input.
- Error messaging includes missing marker and checked path.
- Tests that assert refusal happens prior to parsing.

## Exit Criteria

- Missing `.rhizome/` (or legacy `.rhizome-root`) triggers refusal before parse
  errors.
- Error message includes the marker name and search root.
- No change to parsing semantics beyond ordering.

## Scope

- Event-mode ingestion CLI paths.
- Workspace resolution error reporting.

## Constraints / Invariants

- Refusal ordering change only; no new parsing rules.
- Diagnostics remain deterministic.

## Anchors

- path: src/rhizome/workspace/resolution.py
- path: src/rhizome/porcelain/cli.py

## Dependencies / Enables

- depends_on: docs/tasks/open/workspace_init_and_root_semantics.md
- enables:

## Lifecycle

- state: closed
- progress: 2025-12-22 - task opened
- progress: 2025-12-22 - ordering and diagnostics implemented

## Outcome

- Workspace refusal now happens before ingest reads stdin, with missing marker
  and anchor path included in the error message.
