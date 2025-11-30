# Notebook Projection (Post-1.0)

- Category: Authoring Surface
- Depends on: ../closed/source_tree_projection.md
- Requires: ../closed/source_tree_projection.md
- Enables: None

## Overview

Notebook projection built on the fully stabilized identity, projection, and reducer stack.

## Deliverables

- Projection schema for notebooks using projection UUID identity.
- Deterministic reconstruction of semantic + annotation edges from notebooks.
- Event-based edits for notebook cells; replayable and merge-safe.
- Parity with source-tree projection semantics for metadata and ordering.

## Acceptance

- Round-trip tests for notebook ↔ events ↔ graph matching source-tree expectations.
- Merge/reorder/split scenarios retain UUID identity and pass reducer invariants.
