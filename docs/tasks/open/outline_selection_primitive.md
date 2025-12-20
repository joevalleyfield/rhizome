# Selection Primitive Over Response Outline

- Category: Porcelain / Projection
- Depends on: response_outline_projection.md
- Enables: (none)

## Goal

Allow users to select one or more elements from the response outline projection
and use that selection as input to subsequent commands.

## Motivation

Response outline items are the first stable, human-oriented slices of meaning.
We need a lightweight way to point at those slices without creating canonical
events, enabling follow-on actions to share a single reference.

## Deliverables

- New CLI surface:
  - `rhizome select <selector>`
- Selectors can reference response-outline elements by index or label.
- Sections are selectable, with optional inclusion of descendants.
- Selection is ephemeral but queryable by subsequent commands.
- Refuses to act when no workspace root is present (jurisdiction gate).

## Constraints

- No new schema or event types.
- No persistence beyond ephemeral selection state.
- No follow-on actions or UI beyond the CLI.

## Acceptance

- Tests prove selection by index and label over response-outline output.
- Selection data is available to subsequent commands without emitting events.
- Running outside a workspace root refuses with the existing gate.
