# Workspace Jurisdiction Realization

- Category: Policy / Enforcement
- Depends on: `schema/workspace-root.md`
- Depends on: `docs/tasks/open/workspace_root_examples.md`,
  `docs/tasks/open/workspace_root_enforcement_tests.md`,
  `docs/tasks/open/workspace_root_work_surface_expectations.md`

## Motivation

The workspace root policy defines jurisdiction as a hard boundary, but tooling
still needs concrete examples, refusal expectations, and boundary invariants
that make the contract operational without inventing new semantics. This task
anchors those consequences so future builders can infer correct behavior without
reading the policy prose line-by-line.

## Goal

Make the workspace jurisdiction policy operationally real through examples,
enforcement tests, and work-surface expectations without extending or
reinterpreting the policy.

## Deliverables

- Canonical examples with small directory layouts covering single root, no root,
  nested roots, and explicit import boundary crossing, each ending with a
  one-line required tool behavior statement.
- Enforcement invariants phrased as tests (refusals, nearest-root wins, nested
  roots as hard boundaries, imports require explicit provenance).
- Work-surface expectations for editor/LSP, CLI/TUI, and agent workflows focused
  on sensing jurisdiction rather than configuring it.
- Explicit non-goals section reiterating no new schema, CLI design, UX flows,
  projections, porcelain changes, identity rules, or persistence semantics.

## Current Breakdown

- `docs/tasks/open/workspace_root_examples.md`
- `docs/tasks/open/workspace_root_enforcement_tests.md`
- `docs/tasks/open/workspace_root_work_surface_expectations.md`

## Exit Criteria

- A reader can tell, from this task alone, when tools must refuse to act, when
  imports are required, and how nested roots behave.
- The task introduces zero new semantics beyond `schema/workspace-root.md`.
- The content decomposes cleanly into examples plus testable invariants without
  ambiguity.

## Outcome

- Published canonical layouts in `docs/examples/workspace_root_layouts.md`.
- Captured enforcement invariants in
  `docs/design/workspace_root_enforcement_invariants.md`.
- Documented work-surface expectations in
  `docs/design/workspace_root_work_surface_expectations.md`.
