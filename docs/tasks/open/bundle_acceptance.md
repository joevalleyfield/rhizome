# Task: Bundle Acceptance (v0.6 pivot)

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

## Deliverables

### Spec
- `schema/bundle-acceptance.md` documenting validity buckets, atomicity, and
  CLI shape (added; keep evolving as the implementation lands).

### CLI
- Porcelain `accept-bundle` entry point (`scripts/accept-bundle.py` or
  `tools/accept-bundle.mjs`):
  - accepts a bundle proposal (file/stdin)
  - `--dry-run` default: validates and prints would-be events
  - `--apply`: append events if valid
  - exits non-zero on invalid proposals

### Validator
- Pure function `validate_bundle(proposal, canonical_state) -> List[Message]`
  covering the three buckets:
  - contradicts canonical structure (e.g., semantic cycle, slug collision)
  - internally inconsistent (missing IDs, mismatched outlines)
  - ambiguous mapping (Phase 2; CHOICE prompts)
- Phase 1 scope: `ERROR` outputs only; no auto-fixes.

### Event Emission
- Deterministic mapping from accepted proposal to events:
  - `node_created`, `node_updated`, `edge_created`, `edge_deleted`, etc.
  - batch append to the log; no partial writes.

### Tests / Fixtures
- Pytest or JS equivalent:
  - valid bundle → events → reducer → snapshot matches expectation
  - invalid bundle triggers specific `ERROR` messages (golden fixtures in
    `tests/data/`)

## Non-Goals

- No automatic healing of proposals.
- No UI; interactive disambiguation only in Phase 2.
- No implicit canonical mutations (rename/delete happen via porcelain commands).
