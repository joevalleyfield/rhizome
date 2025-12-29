# Source-Tree vs source_tree Terminology Disambiguation

- Category: docs / terminology
- Outcome: a stable naming convention that cleanly separates human-facing
  terminology from machine identifiers
- In scope: architecture/design docs, schema docs, projection identity
- Out of scope: code changes, schema versioning, or behavior changes
- Success signal: docs use consistent terminology with explicit rules for when
  to use "source-tree" vs "source_tree"

## Goal

Disambiguate the human-facing name of the source-tree surface from the machine
identifier used for projection origins, tags, and anchors.

## Context

Documentation currently interleaves:

- human-facing references ("source-tree projection", "Source Tree")
- machine identifiers (origin `source_tree`, tag `projection:source_tree`)

This creates ambiguity about whether references are conceptual, user-facing, or
identifier-level.

## Open questions

- When referring to the surface/projection in prose, should the canonical term
  be "source-tree", "Source Tree", or "source tree"?
- Should `source_tree` be reserved exclusively for machine identifiers
  (projection origin, tags, anchor tuple), and never appear in prose?
- Should docs normalize all origin identifiers to code formatting (e.g.
  `source_tree`) and all surfaces to human formatting (e.g. "source-tree")?
- Do any documents intend a semantic distinction between "source-tree" and
  "source_tree" beyond formatting, or are they synonyms today?

## Affected references (non-exhaustive)

- `schema/source-tree-projection.md` (origin: `source_tree`, tags, anchors)
- `docs/projection_identity.md` (projection origins)
- `docs/design/source_tree_affordance_contract.md` (P_s / S_s terminology)
- `docs/design/semantic_assumptions.md` (P_s / S_s terminology)
- `docs/porcelain-contract.md` (CLI surface name)
- `docs/architecture_overview.md` and `docs/design/architecture.md`

## Deliverables

- A short terminology note (or updates to existing docs) defining the naming
  convention and the reserved meaning of `source_tree` identifiers.
- A pass over the affected references to align usage with the convention.
