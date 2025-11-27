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

## Progress
- Backbone reducer now handles `annotation_created/updated/deleted/reordered` and preserves ordering metadata on annotations.
- Added regression tests under `tests/reducer/annotations/test_annotation_events.py` covering reorder semantics and edge cleanup on deletion.

## Follow-ups / Dependencies
- Reducer/view/snapshot now expect mapping-form `meta.order`; regenerate any external logs/fixtures that still emit integer order.
