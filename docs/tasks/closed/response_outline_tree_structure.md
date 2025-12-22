# Make Response-Outline Tree-Structured

- Category: Projection / Outline
- Depends on: response_outline_projection.md
- Enables: (none)

## Goal

Update response-outline to use section-as-container semantics with explicit
hierarchy, so outline structure reflects heading containment instead of flat
adjacency.

## Motivation

Flat sections force downstream selection and framing to infer scope
heuristically. A tree-structured outline aligns with common document outline
behavior and makes section ownership explicit for selection and prompts.

## Deliverables

- Tree-structured response-outline projection with section containers.
- Selection updated to operate over section containers and their items.
- Tests demonstrating correct section ownership and nesting.

## Constraints

- No selector language redesign.
- No changes to event ingestion or source parsing.
- No semantic inference; containment is structural only.

## Acceptance

- Sections own content until a peer or parent section appears.
- Selecting a section includes its contained items.
- Nested headings produce nested sections in order.
