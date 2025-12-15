# `<Title: capability lattice / enrichment>`

Status: Legacy template. Prefer `bugfix.md`, `feature.md`, `refactor.md`, or
`planning.md` unless lattice-specific structure is required.

Category: capability lattice Depends on: capability_lattice.md, task templates
projection Enables: enriched capabilities, lattice outputs When to use:
introducing/merging/enriching capabilities and enforcing lattice invariants.

## Goal

Define how capabilities are introduced/merged/enriched and what lattice
invariants must hold.

## Summary

- Outcome sentence (what the lattice enables).
- Mention enrichment sources (templates, bundles, external metadata).

## Identity

- file_id / human_title / stable_uuid (optional, keep slot).

## Anchors

- origin path(s) + sections.

Category: `<capability lattice / enrichment focus>`

## Goal (template)

- `<lattice behavior/invariants; user-facing outcome>`

## Deliverables

- `<artifacts/tests/fixtures>`

## Exit Criteria

- `<observable checks>`

## Why This Matters (optional)

- `<risk/impact rationale>`

## Non-Goals (optional)

- `<what is out of scope>`

## Progress (optional)

- `<timestamped summaries if needed>`

## Notes (optional)

- `<merge/enrichment edge cases>`

## Capabilities

- Capabilities introduced (ids + rationale).

## Dependencies / Enables

- depends_on | enables | instantiates | implements: capability lattice spec,
  template/catalog tasks.
- enables: enriched task graphs, downstream analyses.

## Lifecycle

- state; progress markers.

## Provenance

- projection origin/path; schema_version; generated_at.

## Concern refinements

- Merge rules, deduplication, enrichment precedence.
- Lattice invariants and validation checks.
- Fixtures/commands to generate and verify lattice artifacts.
