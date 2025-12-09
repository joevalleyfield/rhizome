# Identity Provenance Upgrade (Companion to identity_snapshot_epoch_plan.md)

- Category: Identity / Provenance
- Status: companion/brief (use `identity_snapshot_epoch_plan.md` as the umbrella
  with phase tasks; this file captures the concise intent).

## Intent

Preserve opaque, stable node IDs (UUID4/UUID5) with JJ-style change-id traits
(low churn, workspace-independent) while layering in content-addressed
SnapshotId/EpochId plus rewrite-manifest resolution for history thinning,
using JJ as the primary backend and Git only as an optional transport—without
churning projections or TUI behavior.
