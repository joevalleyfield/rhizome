# Viewer Surface Polish (DOT + Visual Encodings)

## Status

Completed

## Goal

Unified and enhanced the DOT viewer surface with stable visual encodings for
node/edge kinds, a consistent legend contract, and predictable rendering across
viewer lenses.

## Motivation

BackboneGraph and projection metadata were already stable. The viewer could
safely expose clearer visual semantics without chasing moving targets. This task
consolidated styling into a formal surface that supports future lenses and
annotation/provenance visualization.

## Dependencies

- BackboneGraph node/edge types stable (met).
- Projection metadata schema stable (met).
- Viewer lens mechanism present (partial but sufficient; no formal spec
  required).
- Snapshot viewer JSON contract stable enough not to break DOT (met).

## Scope

- Defined canonical shapes/colors for:
  - Definition nodes
  - Instance nodes
  - Annotation nodes
  - Cell nodes
- Implemented a stable DOT legend.
- Ensured all styles derived from node/edge metadata (no ad-hoc logic).
- Ensured DOT output round-tripped cleanly under snapshot replay.
- Added focused tests verifying styling invariants.

## Progress

- DOT styling now derives from node metadata with explicit shape/color contracts
  for definitions, instances, annotations, and cells.
- The DOT viewer emits a deterministic legend cluster (`_rhizome_legend_*`) so
  every lens knows what each encoding means.
- Tests now cover legend presence/order and canonical styling invariants for
  each node kind.

## Out of Scope

- New viewer lenses (`cells-only`, `annotations-only`) — tracked separately.
- Annotation/provenance visualization — deferred to downstream tasks.
- Any diff UX changes.

## Acceptance

- DOT output for any snapshot was deterministic given the same reducer state.
- Legend was present, complete, and stable.
- Styling code and tests referenced only canonical metadata + BackboneGraph
  contracts.
- Viewer-CI diffing tests showed no spurious churn under replay.
