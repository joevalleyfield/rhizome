# Conversation Import Bundle Contract

- Category: ingestion / contracts
- Purpose: define how a single conversation import entry point treats container
  artifacts vs single conversation artifacts
- Horizon: conversation import behavior
- Outputs: clarified input contract and acceptance criteria
- Success signal: bundles import without internal invariant errors

## Goal

Clarify the user-facing contract for conversation import when a file contains
multiple conversations (a container), and specify that one file may yield N
conversation identities via the same entry point used for single inputs.

## Deliverables

- Documented contract that bundles are valid inputs, not errors.
- Statement that the same import entry point handles bundles and single
  conversations without requiring format flags when unambiguous.
- Behavioral acceptance criteria for bundle detection and import outcomes.
- Explicit non-goals to prevent scope creep.

## Exit Criteria

- Given a valid OpenAI export containing multiple conversations, import
  completes without error and emits one conversation identity per conversation.
- Errors never reference internal invariants like "exactly one conversation per
  file" or "expected singleton".
- The contract states that bundle inputs are supported without requiring format
  flags when the input is unambiguous.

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

- state: closed
- progress: 2025-01-10 - task opened
- progress: 2025-01-10 - documented bundle contract and single-entry import
  notes
