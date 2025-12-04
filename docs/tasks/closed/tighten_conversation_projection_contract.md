# Tighten Projection CLI Contract

## Status

- **Complete.** Structural and event behavior tests now embed every
  schema-defined invariant and compare CLI output against
  `project_transcript(...)`.
- The structural scenario compares the CLI bundle to the API bundle
  byte-for-byte after UUID/ordering normalization, and the event scenario
  performs the same comparison for JSONL append_message streams.
- The contract is guarded by runnable Behave steps
  (`features/conversation_projection.feature`) and the shared helpers in
  `features/steps/conversation_steps.py`.
- Behave passes locally (`behave features/conversation_projection.feature`), and
  `ci-local.sh` already runs the full suite of Behave tests so the contract
  stays enforced in CI.

## Outcome

- Structural projection assertions now verify node typing, roles, metadata
  blocks, projection ordering, and next-edges exactly as described in
  `schema/conversation-projection.md`.
- Event-mode assertions guard append_message ordering, actor/context/metadata
  consistency, projection IDs, and deterministic ordering before comparing CLI
  vs. API output.
- Reviewers can trace the tightened contract through the updated task (this
  file), the feature, and the step implementations.
