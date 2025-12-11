# Identity Snapshot/Epoch Layer (Node IDs Unchanged)

- Category: Identity / Provenance
- Depends on: schema/ARCHITECTURE.md, docs/status.md
- Enables: identity_provenance_upgrade.md, future epoch compaction tooling

## Context

- Node IDs already behave like JJ change-ids (opaque, stable, low churn, not
  content-tied).
- Goal is additive: keep node identity semantics intact while introducing
  content-addressed SnapshotId/EpochId and a rewrite-manifest resolver for
  history thinning.
- JJ is the primary backend for storage; Git is optional as a transport/dedupe
  layer and never defines semantic identity.

## Invariants

- Node IDs remain UUID4/UUID5-based and unchanged—keep the JJ-style change-id
  stability (opaque, low-churn, workspace-independent).
- Snapshot/Epoch IDs are content-addressed from canonical serialization; the
  canonical spec, module, and fixtures gate integration work (now completed).
- History elision must preserve the ability to resolve old snapshot references.
- JJ-backed storage is preferred; Git is optional and non-semantic.
- Changes are localized and should not churn projections, tests, or the TUI.

## Phases / Tasks

- **P1: Central seam (lightweight)** —
  [`identity_snapshot_epoch_phase1_seam.md`](../closed/identity_snapshot_epoch_phase1_seam.md)
  - Confirm/introduce `rhizome.identity` as the single entry for node ID
    generation; keep UUID-backed behavior identical.
  - Route any straggling UUID4/UUID5 calls through the seam (no behavior
    change).
  - Guardrail tests: parity with prior node ID usage.

- **P2: Snapshot/Epoch primitives** —
  [`identity_snapshot_epoch_phase2_primitives.md`](../closed/identity_snapshot_epoch_phase2_primitives.md)
  - Canonical serialization helpers for semantic state and epoch headers.
  - `snapshot_id_from_state(state_bytes)` and
    `epoch_id_from_header(header_bytes)` using sha256 + stable prefixes (e.g.,
    `rh:snap:`, `rh:epoch:`).
  - Determinism tests (same bytes → same ID; different → different).
- **P2a: Canonical serialization spec** — (completed)
  [`identity_snapshot_epoch_canonical_serialization_spec.md`](../closed/identity_snapshot_epoch_canonical_serialization_spec.md)
  - Stable, platform-independent canonical snapshot/epoch payload definition,
    ordering/encoding rules, float policy, and versioning/migration notes.
  - Bijection guarantees (`state ↔ canonical_bytes ↔ SnapshotId/EpochId`) and
    worked example.
- **P2b: Canonical serialization module** — (completed)
  [`identity_snapshot_epoch_canonical_serialization_module.md`](../closed/identity_snapshot_epoch_canonical_serialization_module.md)
  - Isolated component turning semantic state/headers into canonical bytes and
    sha256-derived SnapshotId/EpochId with explicit version selection.
  - Determinism tests for ordering, exclusion of incidental fields, and float
    handling.
- **P2c: Canonical fixtures & determinism** — (completed)
  [`identity_snapshot_epoch_canonical_fixtures.md`](../closed/identity_snapshot_epoch_canonical_fixtures.md)
  - Golden fixtures for canonical bytes and IDs; cross-environment check script
    proving stability across Python versions/OS/architectures.
- **Gate: Serialization readiness** — (completed)
  [`identity_snapshot_epoch_integration_gate.md`](../closed/identity_snapshot_epoch_integration_gate.md)
  - Projection/storage wiring (P3+) cannot proceed until the spec, module, and
    fixtures are locked and green.

- **P3: Wire into projections** — (completed)
  [`identity_snapshot_epoch_phase3_wiring.md`](../closed/identity_snapshot_epoch_phase3_wiring.md)
  - Data structures for snapshot/epoch headers.
  - Reducers/projections emit SnapshotId/EpochId as additive metadata when
    producing global state; no change to node IDs.
  - Provenance tests confirming reproducible snapshot hashes.

- **P4: JJ-backed snapshot storage (primary)** — (completed)
  [`identity_snapshot_epoch_phase4_jj_storage.md`](../closed/identity_snapshot_epoch_phase4_jj_storage.md)
  - Abstractions to store/load snapshot bytes keyed by SnapshotId.
  - Implementation using JJ’s object store (no Git dependency).
  - Roundtrip tests for storage/retrieval.

- **P5: Optional Git transport** — (completed)
  [`identity_snapshot_epoch_phase5_git_transport.md`](../closed/identity_snapshot_epoch_phase5_git_transport.md)
  - Optional helpers to write/read snapshot bytes as Git blobs for transport or
    dedupe.
  - Ensure Git object IDs do not define semantic identity.
  - Tests proving optional roundtrip without semantic coupling.

- **P6: History rewrite resolver** — (completed)
  [`identity_snapshot_epoch_phase6_resolver.md`](../closed/identity_snapshot_epoch_phase6_resolver.md)
  - Schema for rewrite manifests mapping `old_snapshot_id → new_snapshot_id`
    with optional metadata.
  - `resolve_snapshot_id` that walks manifests (multi-hop, missing-handling).
  - Integrate resolver into provenance lookups; add tests with chained
    manifests.

- **P7: Guardrails & docs** — (completed)
  [`identity_snapshot_epoch_phase7_guardrails.md`](../closed/identity_snapshot_epoch_phase7_guardrails.md)
  - Regression tests proving node IDs did not change and are decoupled from
    snapshot/epoch IDs.
  - Re-run/augment identity projection, task projection, and TUI provenance
    coverage to ensure behavior parity (new metadata only).
  - Document the architectural rule: node IDs are opaque/stable;
    snapshots/epochs are content-addressed and rewrite-aware.

- **P8: Optional UI/tooling** — (completed)
  [`identity_snapshot_epoch_phase8_ui.md`](../closed/identity_snapshot_epoch_phase8_ui.md)
  - Expose SnapshotId/EpochId and rewrite chains in TUI/debug commands.
  - Small CLI helpers to list snapshots/epochs and trace manifest resolution.

## Exit Criteria

- Node identity behavior is unchanged; existing fixtures remain stable.
- Snapshot/Epoch IDs are deterministic and available to provenance layers.
- Rewrite manifests resolve historical snapshot references correctly.
- ci-local.sh stays green with added tests/metadata.
