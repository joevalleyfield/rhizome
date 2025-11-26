# Viewer Annotation Surface — Task

## Goal
Expose annotations through the text, JSON, and DOT viewer surfaces so that the system can be inspected without UI layers.

## Scope
- Extend text-view with annotation listings under each node.
- Extend JSON viewer with `annotations` array or map.
- DOT: add optional annotation subgraph or inline labels.
- Provide stable sorting rules so output is deterministic.
- Ensure snapshot → viewer surfaces align for notebook fast-open.

## Artifacts
- `src/rhizome/view/text.py`
- `src/rhizome/view/json.py`
- `src/rhizome/view/dot.py`
- Golden files under `tests/viewer/annotations/`

## Acceptance
Annotations surface identically across viewer types for a given graph.