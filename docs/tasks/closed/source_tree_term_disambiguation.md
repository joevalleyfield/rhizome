# Source-Tree vs source_tree Terminology Disambiguation

- Category: docs / terminology
- Outcome: a stable naming convention that separates human-facing terminology
  from machine identifiers
- In scope: architecture/design docs, schema docs, projection identity
- Out of scope: code changes, schema versioning, or behavior changes
- Success signal: docs use consistent terminology with explicit rules for when
  to use "source-tree" vs `source_tree`

## Goal

Disambiguate the human-facing name of the source-tree surface from machine
identifiers used for projection origins, tags, and anchors.

## Context

Documentation currently interleaves:

- human-facing references ("source-tree projection", "Source Tree")
- machine identifiers (origin `source_tree`, tag `projection:source_tree`)

This ambiguity hides when a statement is about semantics vs identifiers.

## Open questions

- Should human-facing prose use "source-tree" (or "Source Tree") consistently?
- Should `source_tree` be reserved exclusively for machine identifiers and
  rendered in code formatting in prose?
- Do any documents intend a semantic distinction between "source-tree" and
  `source_tree` beyond formatting, or are they synonyms today?

## Deliverables

- A short terminology note (or updates to existing docs) defining the naming
  convention and reserved usage for `source_tree` identifiers.
- A pass over affected references to align usage with the convention.
