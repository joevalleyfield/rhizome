# Identity Snapshot/Epoch Phase 7 — Guardrails & Docs

- Category: Identity / Provenance
- Depends on: identity_snapshot_epoch_phase6_resolver.md
- Enables: identity_snapshot_epoch_phase8_ui.md

## Goal

Prove node identity stability and behavior parity after introducing
Snapshot/Epoch IDs and rewrite resolution; document the architectural rule.

## Deliverables

- Regression tests confirming node IDs are unchanged and decoupled from
  snapshot/epoch IDs.
- Augmented coverage for identity projection warnings, task projections, and
  TUI provenance views to ensure behavior parity (new metadata only).
- Documentation capturing:
  - Node IDs: opaque, stable, JJ-like; unchanged.
  - Snapshot/Epoch IDs: content-addressed with rewrite support.
  - History rewrite/resolution behavior.

## Exit Criteria

- ci-local.sh (pytest + behave + markdownlint) remains green with new metadata.
- No detectable churn in node identity–driven features.
- Architectural docs reflect the node-vs-snapshot/epoch split.
