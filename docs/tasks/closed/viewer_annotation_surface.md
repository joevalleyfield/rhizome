# Viewer Annotation Surface — Completed

## Goal

Expose annotations through the text, JSON, and DOT viewer surfaces so the system
can be inspected without UI layers.

## Scope (landed)

- Text view lists annotations under each node.
- JSON viewer includes an `annotations` map keyed by target.
- DOT adds annotation styling and inline labels (role/path/order hints).
- Stable sorting rules keep output deterministic.
- Snapshot → viewer surfaces stay aligned for fast-open flows.

## Artifacts

- `src/rhizome/view.py`
- `src/rhizome/tools/viewer.py`
- Golden files under `tests/viewer/annotations/`
- Regression: `tests/viewer/test_annotation_surface.py`

## Acceptance

Annotations surface identically across viewer types for a given graph. Verified
via CLI-driven goldens and deterministic ordering.\*\*\*
