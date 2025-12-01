# Task: Integration Spine (v0.4 Arc)

## Goal

Lock down the groundwork for layout/annotation handling, identifier stability,
and module boundaries so later arcs (flows, bundles, markdown, notebook bridge)
can ship without format churn.

## Status: Completed

- ID stability: appendix added to `schema/ARCHITECTURE.md` plus helpers in
  `src/rhizome/ids.py` with tests.
- Layout/annotation conventions: fixtures and edge doc tweaks added; layout stub
  module present.
- Module seams: view/layout/notebook kept separated; viewer/snapshot CLI in
  place.

## Artifacts

- Fixtures: `tests/data/layout_annotation/` + pytest guard for DAG safety.
- Docs: `schema/edge.md` notes on annotation/layout, `docs/status.md`
  references.
- Helpers: `src/rhizome/ids.py` for stable/random UUIDs.
