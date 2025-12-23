# Conversation Import Diagnostics Tone

- Category: diagnostics / messaging
- Purpose: define user-facing diagnostics when import is well-shaped but
  unsupported
- Horizon: conversation import feedback
- Outputs: diagnostic messaging guidance and acceptance criteria
- Success signal: capability-forward diagnostics replace internal errors

## Goal

Replace internal-constraint errors with capability-forward diagnostics when
import detects a well-formed artifact that is not fully supported.

## Deliverables

- Diagnostic messaging guidance and tone notes.
- Acceptance criteria for when diagnostics are emitted vs refusals.
- Explicit non-goals to avoid new feature work.

## Exit Criteria

- When a bundle is detected, diagnostics state the inferred format and the
  intended action (e.g., "Detected OpenAI export with N conversations; importing
  individually").
- Well-shaped but unsupported content produces diagnostics with partial success
  where possible.
- Diagnostic messages never expose internal invariants or adapter limitations.

## Scope

- User-facing diagnostics for conversation import and ingest.

## Constraints / Invariants

- Diagnostics must remain calm, user-respecting, and capability-forward.
- Refusals remain reserved for malformed or ambiguous inputs.

## Non-Goals

- New commands or UI changes.
- Performance or format-detection heuristics.
- Schema or content normalization changes.

## Notes / Discovery

- Diagnostics should frame limits as "not yet" opportunities rather than
  failure.
- Preferred diagnostics should lead with what was detected and the intended
  action (e.g., "Detected OpenAI export with N conversations; importing
  individually.").

## Anchors

- path: src/rhizome/tools/conversation_bundle.py
- path: src/rhizome/porcelain/cli.py

## Dependencies / Enables

- depends_on: docs/tasks/closed/conversation_import_adapter_stage.md
- enables: docs/tasks/closed/conversation_import_refusal_boundary.md

## Lifecycle

- state: closed
- progress: 2025-01-10 - task opened
- progress: 2025-01-10 - added import diagnostics for OpenAI bundles and
  documented tone notes
