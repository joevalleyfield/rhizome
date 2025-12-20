# Refine Framed Prompt With Section Containers

- Category: Porcelain / Prompt
- Depends on: prompt_framed_materialization.md
- Enables: (none)

## Goal

Update framed prompt generation to treat section containers as the primary unit
of focus expansion, aligning output with response-outline hierarchy.

## Motivation

Response-outline now models sections as containers. Framed prompt output should
leverage that structure so selecting a section yields its full body without
pulling in siblings or unrelated content.

## Deliverables

- When selection resolves to a section:
  - Frame upward (response -> prompt).
  - Emit the selected section's title, prose, and contained primary items in
    order.
  - Do not include sibling sections or descendants outside the selected
    container.
- When selection resolves to an item, emit only that item with framing.
- Tests covering:
  - Section selection includes its full body.
  - Item selection includes only the item with framing.

## Constraints

- Structural expansion only; no semantic heuristics.
- No selector language changes.
- No LLM calls.
- No event emission or canon mutation.
- Output to stdout only.

## Acceptance

- Framed prompt output follows section container boundaries exactly.
- Item selections do not pull section siblings or unrelated items.
