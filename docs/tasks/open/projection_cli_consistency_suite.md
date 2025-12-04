# Projection CLI consistency suite

## Goal

Ensure every projection surface exposed via `python -m rhizome.tools.<surface>`
can be validated end-to-end by comparing the CLI-generated bundle/log against
the same data produced by the internal projection API. Catch regressions in
output shape, metadata, ordering, and required fields before they escape into
releases.

## Scope

- Define a shared approach for loading CLI output, normalizing UUIDs/ordering,
  and asserting parity with the API projection for both structural bundles and
  event streams.
- Start with conversation projection: the Behave feature already now compares
  the CLI bundle/log with `project_transcript` for structural and event modes.
- Extend the pattern to other projections (markdown, notebooks, etc.) by adding
  new Behave scenarios or pytest helpers that:
  1. Run the CLI for a given surface and capture its output.
  2. Run the matching API entry point (e.g.,
     `rhizome.markdown.projection.project_transcript`).
  3. Normalize both outputs (strip UUIDs, sort nodes/edges, compare metadata
     blocks).
  4. Assert byte-for-byte equivalence or equality of normalized dictionaries.
- Where CLI outputs JSONL (event logs), also normalize `prev`/`hash` fields
  before comparison.
- Capture the normalization helpers in `features/steps/…` or a shared test
  utility so the same contract can be reused.

## Acceptance

- Conversation projection now serves as the reference implementation; its
  feature enforces CLI/API equivalence in both modes.
- Additional surfaces adopt the same CLI vs API parity checks before being
  marked complete.
- The suite is runnable via `ci-local.sh` (which already runs all Behave
  features) so the comparisons stay red/green in CI.

## Progress

- Conversation projection feature is the template (structural + event) and
  already guards CLI/API parity.
- Markdown projection scenario now runs the CLI, reads
  `artifacts/markdown_bundle/simple.json`, and compares it to
  `rhizome.markdown.parse_markdown_bundle`.
- Locally verified via `behave features/markdown_bundle.feature`; consistent
  normalization helpers can be refactored into shared utilities once more
  surfaces land.
- Added a session-level fixture in `tests/conftest.py` that removes stray
  `events.jsonl`/`snapshot.json` from the repo root before and after the suite
  so CLI regression fixtures start from a known clean slate.
