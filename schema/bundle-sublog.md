# Bundle→Sublog Provenance Operator

The **provenance** operator maps a bundle (nodes + edges + projection hints) to
the minimal event sublog that produced it. It is analogous to `git blame`:
project current semantic state back onto the causal events without synthesizing
new mutations or diffs.

## Inputs

- Bundle definition (`id`, `nodes`, `edges`, `events`, `metadata`).
- Full event log (append-only, hash-chained).

## Outputs

- Ordered event sublog that:
  - includes `node_created` / `node_updated` / `node_deleted` for bundle nodes,
  - includes `edge_created` / `edge_deleted` connecting those nodes,
  - preserves projection metadata needed for UUID stability,
  - preserves original `prev` / `hash` chaining.

## Guarantees

- Deterministic: same bundle + log → identical sublog.
- Replayable: reducing the sublog reconstructs exactly the bundle’s graph slice.
- Closed: no off-bundle state leaks into the sublog.
- Non-synthetic: no diffing or patch generation; only existing events are
  filtered.

## Notes

- Implemented by `rhizome.tools.bundle provenance` and
  `rhizome.bundles.bundle_to_event_sublog` (library).
- Bundles are semantic surfaces; provenance provides the “meaning → causality”
  contraction, complementing reducer replay (“causality → meaning”).
