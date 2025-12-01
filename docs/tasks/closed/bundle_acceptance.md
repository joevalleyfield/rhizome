# Task: Bundle Acceptance (v0.6 pivot) — Done

## Goal

Define and implement the deterministic acceptance layer that turns bundle
proposals (often from Markdown) into canonical events or rejects them cleanly.

## Why This Matters

- Closes the authoring loop: Markdown → Bundle → Accept → Events → Graph →
  Snapshot → Markdown.
- Keeps the event log sane via atomic acceptance (all-or-nothing).
- Prevents heuristics from mutating canonical state; forces proposals to be
  well-formed.
- Establishes the porcelain boundary for explicit mutations (rename/delete).

## Completed Deliverables

- Spec: `schema/bundle-acceptance.md` (validity buckets, atomicity, CLI shape)
  and `docs/authoring-loop.md` walkthrough.
- CLI: porcelain `bundle accept` supports JSON/YAML or `--from-md`, dry-run by
  default, `--apply`, `--snapshot`, `--actor/--context`.
- Validator: `validate_bundle` in `src/rhizome/bundle_acceptance.py` covers
  canonical conflicts, internal inconsistency, and semantic DAG cycles (Phase 1
  errors only).
- Event emission: deterministic `node_created/node_updated/edge_created` planned
  in `_emit_events` with atomic acceptance (no partial writes).
- Tests: pytest coverage for valid/invalid proposals and markdown round-trip in
  `tests/bundles/test_bundle_acceptance.py`, porcelain smoke + snapshot
  round-trip in `tests/porcelain/test_bundle_accept_from_md.py` and
  `tests/porcelain/test_bundle_accept_round_trip.py`.

## Notes

- Acceptance is deterministic and non-healing; porcelain handles explicit
  mutations (rename/delete) separately.
- Ambiguity handling (CHOICE/SUGGEST) remains a follow-on (Phase 2).
