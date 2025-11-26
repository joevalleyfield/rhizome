# Annotation Reducer Integration — Task

## Goal
Integrate the new annotation contract into the reducer so annotation-nodes gain a first-class lifecycle.

## Scope
- Reducer rules for annotation create/update/delete events.
- Attachment logic for annotation edges.
- Enforcement of annotation ordering.
- Merging semantics for identical annotation keys.
- Design + implement conflict rules (if any).
- Integrate with BackboneGraph invariants.

## Artifacts
- `src/rhizome/reducer/annotations.py`
- Updates to `schema/reducer.md`
- Validation tests in `tests/reducer/annotations/`

## Acceptance
Given an event sequence, annotation projection is deterministic and stable under replay.