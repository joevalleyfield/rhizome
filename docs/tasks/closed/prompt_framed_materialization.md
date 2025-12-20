# Add Framed Prompt Materialization

- Category: Porcelain / Prompt
- Depends on: selection_prompt_generation.md
- Enables: (none)

## Goal

Provide a framed prompt materialization mode that includes minimal structural
context for selected content, without invoking any LLM or changing selection
semantics.

## Motivation

The existing prompt output references selection content but omits the
surrounding context needed to understand a slice of response. Framing each
selection with its ancestor chain (item -> section -> response -> originating
prompt) enables focused follow-up questions without reintroducing full-thread
context or heuristics.

## Deliverables

- New CLI surface:
  - `rhizome prompt --framed`
- Behavior:
  - Reads `tmp/selection.json`.
  - For each selected entry, derives the ancestor frame up to the nearest
    `prompt_captured` event.
  - Renders structured output:
    - Original question
    - Relevant response section
    - Code (when present)
    - Question (user-supplied)
  - Frames multiple selections independently in order.
  - Refuses to act when no workspace root is present (jurisdiction gate).

## Constraints

- Framing is structural, not heuristic.
- No new selector syntax.
- No LLM calls.
- No canon mutation or event emission.
- Output to stdout only.

## Acceptance

- Tests cover:
  - Section-only selection.
  - Section+item selection.
  - Empty selection (graceful refusal). \*\*\* End Patch}"}%
