# Source-Tree No-Tunneling Enforcement

- Category: Projections / Source-tree / Guardrails
- Depends on: docs/tasks/open/source_tree_serialization_operational_audit.md
- Enables: contract-compliant projection behavior

## Motivation

The serialization contract forbids smuggling semantic meaning through file
paths, directory structure, or annotation bodies. Documentation is clear, but
mechanical guardrails are not yet explicit.

## Goal

Introduce explicit checks in source-tree planning/materialization to prevent
semantic tunneling and to surface violations as refusals or diagnostics.

## Deliverables

- Checks that reject or diagnose metadata-only semantics encoded in filenames or
  directory structure.
- Validation that annotation bodies are not treated as payload carriers for
  non-annotation nodes.
- Clear diagnostics when tunneling patterns are detected.

## Acceptance criteria

- Projection refuses or flags attempts to encode semantic payloads solely in
  file paths or annotation bodies.
- Existing legitimate projection hints remain supported.
- No changes to canonical serialization format or node kinds.

## Non-goals

- No new projection types or lift rules beyond guardrails.

## Closure

- Status: closed
- Closed on: 2025-01-14
