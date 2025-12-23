# Any-Child Indexing In Selectors

- Category: planning / execution
- Purpose: allow positional selection independent of kind
- Horizon: near-term selector grammar expansion
- Outputs: any-child indexing syntax and tests
- Success signal: users can select by raw child position (e.g., `[3]/[4]`)

## Goal

Introduce a selector syntax for positional child selection regardless of node
kind, to align with positional `path` output and ease navigation when kinds are
unknown.

## Deliverables

- Selector grammar supporting any-child indexing (e.g., `[3]/[4]` or `*[3]`).
- Clear precedence rules when mixed with kind selectors.
- Documentation and tests for the new syntax.

## Exit Criteria

- Users can select the Nth child without specifying a kind.
- Any-child traversal works with both child (`/`) and descendant (`//`) axes.
- Syntax is documented with examples and error behavior.

## Scope

- Selection grammar changes only; projection and semantics unchanged.
- Keep existing kind-based selectors intact.

## Messiness / Constraints

- Allowed: new syntax and parsing rules.
- Not allowed: breaking existing selector behavior.

## Notes

- `*[3]` may be redundant; consider `[3]` as shorthand for any-child.
- Align with positional `path` output from selection results.

## Threading (registry and graph fields)

- Identity:
  - file_id: docs/tasks/closed/selection_anychild_indexing.md
  - human_title: Any-child indexing in selectors
- Anchors:
  - origin: docs/selection.md
  - path: schema/selection.md

## Lifecycle

- state: closed
- progress: 2025-12-22 - task opened
- progress: 2025-12-22 - added any-child indexing syntax and tests
