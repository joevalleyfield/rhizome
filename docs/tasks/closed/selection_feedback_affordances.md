# Selection Feedback Affordances

- Category: planning / execution
- Purpose: provide better visibility into what a selection matched
- Horizon: near-term UX improvement
- Outputs: selection feedback options for container nodes
- Success signal: users can inspect a selection subtree without re-deriving
  paths

## Goal

Offer optional feedback modes for `rhizome select` and/or a follow-up command
that renders the currently saved selection, including subtree previews for
container nodes that otherwise show no payload.

## Deliverables

- One or more of:
  - `rhizome select --tree` to render a subtree view of each entry.
  - `rhizome select --preview` to show a bounded snippet per entry.
  - `rhizome select --show` to render the active selection after the fact.
- Documentation describing when to use each mode.
- Tests covering selection output for container nodes.

## Exit Criteria

- Container selections can render visible structure on demand.
- Selection JSON output remains stable unless a new flag is used.
- Examples are copy/pasteable and explain the output shape.

## Scope

- Feedback only; do not change selection semantics.
- Keep default output unchanged unless a flag is supplied.

## Messiness / Constraints

- Allowed: additional output modes, optional flags.
- Not allowed: changing selection path semantics or selector grammar.

## Threading (registry and graph fields)

- Identity:
  - file_id: docs/tasks/closed/selection_feedback_affordances.md
  - human_title: Selection feedback affordances
- Anchors:
  - origin: docs/selection.md
  - path: schema/selection_surface_contracts.md

## Lifecycle

- state: closed
- progress: 2025-12-22 - task opened
- progress: 2025-12-22 - added `rhizome select --tree` output, docs, and tests
