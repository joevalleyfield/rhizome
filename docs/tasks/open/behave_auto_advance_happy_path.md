# Behave: Auto-Advance Happy Path

- Category: Behave / Projections / Synchrony
- Depends on:
  - docs/tasks/closed/automatic_complete_projection_advancement.md
- Enables: end-to-end verification of default workspace synchrony

## Motivation

Auto-advancing the declared complete projection is a core default-path
affordance, but we currently lack a Behave feature that asserts the full
workflow without manual projection steps.

## Goal

Add a Behave scenario that exercises the default happy path: init → import
(event-producing) → observe, with automatic projection advancement and no
planned-only state.

## Deliverables

- New Behave scenario (or feature) that:
  - initializes a workspace (default, non-bare)
  - performs an event-producing operation (e.g. conversation import)
  - verifies the complete projection is advanced automatically
  - verifies no "planned-only" output is left behind
  - verifies the source-tree surface reflects the edit immediately while
    canonical serialization is advanced or scheduled per policy
  - does not call explicit projection CLI flags

## Acceptance criteria

- Scenario passes without manual projection invocation.
- The declared complete projection is synchronized to the event frontier.
- Canonical serialization advancement may lag, but drift is bounded and visible.
- Behavior matches the default workspace configuration.

## Non-goals

- No new CLI flags or commands.
- No changes to projection semantics.
