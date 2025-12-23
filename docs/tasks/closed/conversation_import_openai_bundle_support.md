# Conversation Import OpenAI Bundle Support

- Category: ingestion / contracts
- Purpose: allow OpenAI exports that contain multiple conversations to import
  via the standard conversation path
- Horizon: conversation import behavior
- Outputs: bundle-aware OpenAI parsing, deterministic events per conversation,
  tests covering bundle imports
- Success signal: OpenAI bundle import completes without "exactly one
  conversation" errors

## Goal

Ensure OpenAI `conversations.json` bundles import through the standard
conversation entry point, emitting events per conversation without colliding
identity or breaking single-conversation behavior.

## Deliverables

- Bundle-aware OpenAI parsing that accepts N conversations.
- Deterministic identity scoping per conversation in a bundle.
- Tests for bundle import through projection and porcelain CLI.

## Exit Criteria

- Bundle JSON imports without refusal.
- Single-conversation JSON imports preserve prior IDs and behavior.
- Events from different conversations do not collide on context/identity.

## Scope

- OpenAI JSON exports with multiple conversations.
- Conversation projection and porcelain import flow.

## Constraints / Invariants

- Preserve deterministic identity for single-conversation imports.
- Do not add new schemas or rewrite message content.

## Non-Goals

- UI/TUI changes or new commands.
- Performance tuning or schema expansion.
- Additional format detection beyond OpenAI bundle handling.

## Notes / Discovery

- The refusal stemmed from `parse_openai_json` enforcing a singleton list.
- `project_openai_json` was used by import paths, so bundle support needed to
  land in projection, not only CLI.
- Per-conversation paths are derived from `id` when available to prevent UUID
  collisions across conversations; single-conversation imports keep the base
  path for stability.

## Anchors

- path: src/rhizome/conversation/projection.py
- path: tests/conversation/test_conversation_projection.py
- path: tests/porcelain/test_import_cli.py
- path: tests/data/conversation/openai_bundle.json

## Dependencies / Enables

- depends_on:
- enables: docs/tasks/closed/conversation_import_diagnostics_tone.md

## Lifecycle

- state: closed
- progress: 2025-01-10 - task opened (retroactive)
- progress: 2025-01-10 - implemented bundle-aware OpenAI parsing and tests
