# Minimal Conversation View for Prompt/Response Events

- Category: Porcelain / View
- Depends on: ingest_prompt_response_stdin.md
- Enables: (none)

## Goal

Provide a minimal CLI view that pairs the most recent prompt/response events for
inspection, without introducing new schema or conversation identifiers.

## Motivation

We can ingest prompt and response events, but there is no way to see them as a
single conversational unit. A minimal view helps validate ordering, debug
ingest, and anchor rewind inspection without adding persistence semantics.

## Deliverables

- New CLI surface:
  - `rhizome conversation last`
- Behavior:
  - Scans recent events.
  - Finds the most recent `response_captured` event.
  - Pairs it with the nearest preceding unmatched `prompt_captured` event.
  - Renders the prompt and response together with full text.
- Refuses to act when no workspace root is present (jurisdiction gate).

## Constraints

- Read-only view.
- No new schema or event types.
- No conversation IDs, branching logic, or multiple-conversation output.
- No persistence, projections, or graph traversal.

## Acceptance

- Tests prove correct pairing from event order and render full prompt/response
  content.
- Running the command outside a workspace root refuses with the existing gate.
