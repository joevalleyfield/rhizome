# Projection & Identity Architecture

## Goal
Establish the architectural rules governing how source artifacts (Markdown, notebooks, flowspecs, external tools) project into the canonical Node/Edge/Event graph — with identity stability at the center.

Projection is now upstream of notebook integration.

## Scope
- Define projection boundaries: what is considered source-of-truth vs derived.
- Identity assignment rules (stable IDs, projection keys, invariants).
- How projections produce:
  - definition-nodes
  - instance-nodes
  - annotation-nodes
- Reprojection semantics: what re-running projection can change or preserve.
- Canonical sort rules for produced nodes.
- Interaction with the append-only event log.

## Artifacts
- `schema/projection.md`
- Update `ARCHITECTURE.md` to include projection contract.
- Add utility: `src/rhizome/projection/identity.py`
- Basic tests verifying stability under reparse.

## Acceptance
Given the same source, projection is deterministic.
Given modified source, identity stability holds for unaffected parts.

## Progress
- Added projection anchors (`projection_hints`) to node/annotation metadata and event `metadata.projection` to support stable reprojection identity.
