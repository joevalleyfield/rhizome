# Conversation Import Bundle Contract

- Category: ingestion / contracts
- Purpose: define how conversation import treats container artifacts vs single
  conversation artifacts
- Horizon: conversation import behavior
- Outputs: clarified input contract and acceptance criteria
- Success signal: bundles import without internal invariant errors

## Goal

Clarify the user-facing contract for conversation import when a file contains
multiple conversations (a container), and specify that one file may yield N
conversation identities.

## Deliverables

- Documented contract that bundles are valid inputs, not errors.
- Behavioral acceptance criteria for bundle detection and import outcomes.
- Explicit non-goals to prevent scope creep.

## Exit Criteria

- Given a valid OpenAI export containing multiple conversations, import completes
  without error and emits one conversation identity per conversation.
- Errors never reference internal invariants like "exactly one conversation per
  file" or "expected singleton".
- The contract states that bundle inputs are supported even when no flags are
  provided.

## Scope

- Conversation import behavior for container inputs (e.g., OpenAI
  `conversations.json`).
- Clarification of input semantics, not implementation details.

## Constraints / Invariants

- One file may yield N conversation identities.
- Downstream event invariants remain unchanged.

## Non-Goals

- UI/TUI affordances or new commands.
- Performance work.
- Schema expansion or content rewriting.
- New selection predicates or heuristics beyond format detection.

## Notes / Discovery

- The ingest path already recognizes OpenAI exports but rejects bundles too
  early; this task reframes that as a valid input class.

## Anchors

- path: schema/conversation-projection.md
- path: src/rhizome/conversation/projection.py

## Dependencies / Enables

- depends_on:
- enables: docs/tasks/open/conversation_import_adapter_stage.md

## Lifecycle

- state: open
- progress: 2025-01-10 - task opened
