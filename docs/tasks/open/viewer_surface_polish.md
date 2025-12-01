# Viewer Surface Polish (DOT + Visual Encodings)

## Status
Open

## Goal
Unify and enhance the DOT viewer surface with stable visual encodings for node/edge kinds, a consistent legend contract, and predictable rendering across viewer lenses.

## Motivation
BackboneGraph and projection metadata are now stable. The viewer can safely expose clearer visual semantics without chasing moving targets. This task consolidates styling into a formal surface that supports future lenses and annotation/provenance visualization.

## Dependencies
- BackboneGraph node/edge types stable (met).
- Projection metadata schema stable (met).
- Viewer lens mechanism present (partial but sufficient; no formal spec required).
- Snapshot viewer JSON contract stable enough not to break DOT (met).

## Scope
- Define canonical shapes/colors for:
  - Definition nodes  
  - Instance nodes  
  - Annotation nodes  
  - Cell nodes  
- Implement a stable DOT legend.
- Ensure all styles derive from node/edge metadata (no ad-hoc logic).
- Ensure DOT output round-trips cleanly under snapshot replay.
- Add focused tests verifying styling invariants.

## Out of Scope
- New viewer lenses (`cells-only`, `annotations-only`) — tracked separately.
- Annotation/provenance visualization — deferred to downstream tasks.
- Any diff UX changes.

## Acceptance
- DOT output for any snapshot is deterministic given the same reducer state.
- Legend is present, complete, and stable.
- Styling code and tests reference only canonical metadata + BackboneGraph contracts.
- Viewer-CI diffing tests show no spurious churn under replay.