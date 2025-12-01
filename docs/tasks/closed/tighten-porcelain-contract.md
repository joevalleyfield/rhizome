# Task: Tighten Porcelain Contract (v0.7 alignment) — Completed

## Summary

The porcelain interface now matches the architectural invariants of the event
layer, reducer, and bundle-acceptance contract. Prototype-era behaviors were
removed, `bundle accept` became the atomic multi-node mutation path, `edit` and
`link` enforce invariants, and docs/tests were updated to reflect the stable
surface.

## What changed

- Documented `bundle accept` as the canonical porcelain mutation path and the
  only atomic multi-node mechanism.
- Unified `$EDITOR` and `--from-body` edits so they update `meta.modified`, emit
  `node_updated`, and write YAML deterministically in an atomic path.
- Made `link` invariant-safe: DAG enforcement and duplicate semantic edge
  rejection before emitting `edge_created`.
- Removed prototype `bundle apply`; `bundle accept --apply` is the materialize
  path, aborting on any invalid proposal.
- Split porcelain (intent + canonical events) vs tool commands (mechanical)
  clearly in the contract.
- Added a Porcelain Truth Table covering events, YAML writes, invariants, and
  atomicity per verb.

## Notes

The porcelain layer is now stable for the v0.7 authoring loop Markdown → Bundle
→ Accept → Events → Snapshot → Markdown. Tests (pytest + Behave) cover the new
behavior, and the contract doc is the authoritative map for the porcelain
surface.\*\*\*
