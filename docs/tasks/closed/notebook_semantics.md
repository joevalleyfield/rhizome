# Notebook Semantics (v0.9) – Delivered

## Completed scope

- Cell event schema: `schema/cell_event.md` defines
  `cell_created|updated|deleted|executed` payloads with outputs.
- Reducer projection: cell events map to annotation nodes with execution history
  and deterministic ordering.
- Viewer surfaces: text/JSON/DOT render cells (boxed with legend in DOT; inline
  language/source/outputs in text); CLI flags `--cells-only` and
  `--show-cell-outputs`.
- Snapshot alignment: structured bodies preserved; snapshot diff CLI added.
- Bundles: bundle sublogs include cell\_\*; cell nodes render in subgraphs.
- Tests: replay/snapshot parity, multi-execution history, bundle sublog, viewer
  DOT, snapshot diff.

## Follow-ups

- Color/styling for DOT legend and cell nodes.
- JSON viewer test asserting execution history presence.
- Add CLI examples to README/docs for `viewer graph --cells-only` and
  `snapshot diff`.
- Provenance/annotation edges and snapshot diff UX beyond structural lists.
