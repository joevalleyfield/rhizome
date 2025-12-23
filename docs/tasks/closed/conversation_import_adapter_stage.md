# Conversation Import Auto-Detection Contract

- Category: ingestion / contracts
- Purpose: define a single import entry point that auto-detects input format and
  shape before emitting conversation events
- Horizon: conversation import pipeline
- Outputs: clarified detection contract and acceptance criteria
- Success signal: import works without format flags for unambiguous inputs

## Goal

Define a single conversation import entry point that accepts whatever the user
hands it and determines how to import it (format, schema, and whether it is a
bundle vs singleton) without requiring user flags when the input is unambiguous.

## Deliverables

- Documented auto-detection contract (inputs, outputs, and responsibilities).
- Acceptance criteria that cover format detection and bundle decomposition.
- Explicit non-goals to keep scope tight.

## Exit Criteria

- Given a container artifact, the system splits it into N conversation
  identities for downstream emission.
- Given a single-conversation artifact, the system emits exactly one
  conversation identity.
- The import entry point requires no flags (for JSON/markdown/bundle) when the
  input is unambiguous.

## Scope

- Contract clarification for the import entry point and detection behavior, not
  implementation changes.

## Constraints / Invariants

- Downstream event structure and replay invariants remain unchanged.
- Detection does not rewrite content; it only infers format and splits bundles.

## Non-Goals

- Content rewriting or enrichment.
- New selection predicates or schema expansion.
- OpenAI-specific behavior beyond format detection.

## Notes / Discovery

- The contract removes a question the user should never answer: format or
  artifact type.

## Anchors

- path: schema/conversation-projection.md
- path: src/rhizome/conversation/projection.py

## Dependencies / Enables

- depends_on: docs/tasks/closed/conversation_import_bundle_contract.md
- enables: docs/tasks/closed/conversation_import_diagnostics_tone.md

## Lifecycle

- state: closed
- progress: 2025-01-10 - task opened
- progress: 2025-01-10 - added auto-detect import entry point and flagless CLI
  path
