# Identity Provenance Upgrade (Companion to identity_snapshot_epoch_plan.md)

- Category: Identity / Provenance
- Status: closed (plan completed via identity_snapshot_epoch_plan.md phases)

## Intent

Preserve opaque, stable node IDs (UUID4/UUID5) with JJ-style change-id traits
(low churn, workspace-independent) while layering in content-addressed
SnapshotId/EpochId plus rewrite-manifest resolution for history thinning, using
JJ as the primary backend and Git only as an optional transport—without churning
projections or TUI behavior.

## Outcome

- All identity phases (P1–P8) implemented and closed under
  `identity_snapshot_epoch_plan.md`, covering canonical spec/module/fixtures,
  JJ/Git storage, rewrite resolver, guardrails, and UI/CLI/TUI/bundle identity
  surfacing.
- Node IDs remain UUID-based and unchanged; SnapshotId/EpochId are deterministic
  and rewrite-aware across projections and tooling.
