# Conversation Import Refusal Boundary

- Category: ingestion / refusal
- Purpose: clarify when import should refuse vs proceed with diagnostics
- Horizon: conversation import guardrails
- Outputs: refusal boundary contract and acceptance criteria
- Success signal: refusals trigger early with actionable context

## Goal

Define the refusal boundary so malformed or ambiguous inputs are rejected early
with actionable context, while well-formed inputs proceed with diagnostics.

## Deliverables

- Refusal boundary contract with examples.
- Acceptance criteria for refusal messaging content.
- Explicit non-goals to constrain scope.

## Exit Criteria

- Refusal triggers only on malformed or ambiguous inputs.
- Refusal messages report what was inferred and why the import stopped.
- Refusals never reference internal invariants or adapter structure.

## Scope

- Refusal behavior for conversation import and ingest.

## Constraints / Invariants

- Refusal occurs before deep ingest work.
- Diagnostics remain preferred when inference succeeds.

## Non-Goals

- New parsing heuristics or format detectors.
- UI/TUI changes or new commands.
- Performance optimizations.

## Notes / Discovery

- This task tightens the line between "can't parse" and "can parse but not yet
  supported."

## Anchors

- path: src/rhizome/conversation/projection.py
- path: src/rhizome/tools/conversation_bundle.py

## Dependencies / Enables

- depends_on: docs/tasks/closed/conversation_import_diagnostics_tone.md
- enables:

## Lifecycle

- state: open
- progress: 2025-01-10 - task opened
