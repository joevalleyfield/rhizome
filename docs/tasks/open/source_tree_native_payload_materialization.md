# Source-Tree Native Payload Materialization

- Category: Projections / Source-tree / Materialization
- Depends on: docs/tasks/open/source_tree_serialization_operational_audit.md
- Enables: trustworthy native editing workflows

## Motivation

The serialization contract requires native payloads to be materialized when a
node’s content has a natural file form. The carrier currently writes only
metadata YAML, leaving native payload materialization unimplemented.

## Goal

Materialize native payload files alongside metadata for supported body formats,
consistent with the source-tree planner’s paired content conventions.

## Deliverables

- Carrier materialization writes paired content files for text-like payloads
  (e.g., `anchor.content.md`, `anchor.content.txt`, etc.).
- Metadata YAML preserves identity/kind/edges and references the content
  without reinterpreting it.
- Diagnostics when a body format cannot be emitted natively.

## Acceptance criteria

- Source-tree materialization produces human-openable content files for
  supported formats without losing canonical fields.
- Round-trip through `filesystem → events → snapshot → exporter` preserves the
  body content and format.
- No payload content is forced into annotation bodies.

## Non-goals

- No changes to node kinds or canonical serialization formats.
- No new CLI flags or projection types.
