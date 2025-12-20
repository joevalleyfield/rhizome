# Response Decomposition Projection

- Category: Projection / View
- Depends on: conversation_last_view.md
- Enables: (none)

## Goal

Provide a recomputable projection that splits the most recent response into
addressable parts for inspection, without introducing persistence or schema
changes.

## Motivation

Long responses often bundle code, explanations, and lists. A lightweight
projection lets users focus on a specific part without duplicating context or
mutating the canonical event log.

## Deliverables

- New CLI surface:
  - `rhizome projection response-split --last`
- Behavior:
  - Uses the response resolved by `rhizome conversation last`.
  - Splits content into parts using simple heuristics:
    - fenced code blocks
    - paragraphs
    - bullet lists (optional)
  - Emits derived nodes (discardable projection output only):
    - type: `ResponsePart`
    - fields:
      - `part_type` (code | prose | list | unknown)
      - `content` (verbatim slice)
      - `source_response_id`
- Refuses to act when no workspace root is present (jurisdiction gate).

## Constraints

- Read-only derivation; no persistence beyond projection cache.
- No new schema or event types.
- No semantic labeling, editing, or promotion.

## Acceptance

- Tests demonstrate stable decomposition from a known response fixture.
- Running the command outside a workspace root refuses with the existing gate.
