# Stdin Ingest Primitives for Prompt/Response Capture

- Category: Porcelain / Ingest
- Depends on: workspace_root_resolution_primitive.md
- Enables: (none)

## Goal

Add minimal stdin-based ingestion for prompt/response capture as append-only
Rhizome events, without introducing new projection or linking semantics.

## Motivation

We need a first-class, append-only way to capture LLM interactions as raw events
so they can be replayed deterministically. Today there is no stdin entry point
that records prompts or responses without interpretation, which blocks using
Rhizome as a canonical log for conversational provenance.

## Deliverables

- New CLI surface:
  - `rhizome ingest prompt`
  - `rhizome ingest response`
- Event definitions:
  - `prompt_captured`
  - `response_captured`
- Each subcommand:
  - Reads full stdin as raw text (verbatim capture).
  - Emits a single append-only event with `tool = "ChatGPT"` metadata and a
    timestamp via existing event mechanisms.
  - Advances HEAD and leaves the working copy empty.
  - Refuses to act when no workspace root is present (jurisdiction gate).

## Constraints

- No new schema beyond the two events.
- No parsing, inference, or auto-linking.
- No conversation IDs or follow-up anchoring.
- No UI changes.

## Acceptance

- Tests prove:
  - stdin is captured verbatim.
  - HEAD advances on append.
  - rewind restores prior state.
- Running the commands outside a workspace root refuses with the existing gate.

## Outcome

- Added `rhizome ingest prompt|response` CLI commands to capture stdin as
  `prompt_captured`/`response_captured` events with `tool = "ChatGPT"`.
- Allowed the new event types in the event log and reducer as no-ops.
- Added CLI tests for verbatim capture, hash-chain advancement, and rewind
  equivalence, plus refusal without a workspace root.
