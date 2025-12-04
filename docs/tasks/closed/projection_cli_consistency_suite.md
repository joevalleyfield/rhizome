# Projection CLI consistency suite

## Summary

- Validated the CLI/API parity goal for conversation projection (structural +
  event) with Behave steps that normalize UUIDs/ordering and compare the CLI
  bundle/log to `project_transcript(...)`.
- Added the same parity guard to the markdown bundle scenario so the CLI output
  must equal `rhizome.markdown.parse_markdown_bundle`.
- Introduced shared normalization helpers under
  `features/steps/projection_helpers.py` and reused them for conversation,
  markdown, and a new source-tree dry-run comparison.
- Added a source-tree scenario that compares
  `projection source-tree --format json` against `plan_source_tree_changes` and
  documented the shared expectations.
- Added a session-scoped pytest fixture that purges
  `events.jsonl`/`snapshot.json` before and after the suite so CLI projections
  see a clean slate.
- Added a projection round-trip scenario that verifies
  `rhizome.tools.notebook_bridge` events match `session_to_events(...)`.

## Outcome

- The stretched CLI/API parity assertions now live in the conversation,
  markdown, and source-tree Behave suites, and `ci-local.sh` already invokes the
  Behave runner to keep these comparisons red/green.
- Shared normalization utilities (bundles + event sequences) reduce duplication
  across the scenarios and make adding new surfaces simpler.
- Tests: `behave features/conversation_projection.feature`,
  `behave features/markdown_bundle.feature`,
  `behave features/source_tree_projection.feature`,
  `behave features/projection_roundtrip.feature`.
