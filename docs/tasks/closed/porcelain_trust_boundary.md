# Porcelain Trust Boundary & Audit

- Category: Security / Provenance
- Depends on: identity_snapshot_epoch_plan.md (closed),
  semantic_chunking_arc.md, interactive_editing_porcelain.md
- Enables: multi-user porcelain scenarios, audit-ready event streams

## Goal

Define trust boundaries for porcelain event emission (TUI/CLI/editor), covering
authn/authz assumptions, audit requirements, and safeguards against untrusted or
malformed events entering append-only logs.

## Deliverables

- Threat model for porcelain event submission (local vs shared log) and
  corresponding authn/authz posture.
- Validation rules and rejection paths for malformed or unauthorized events
  before they enter the append-only stream; provenance metadata expectations.
- Audit/traceability requirements: who/what initiated events, linkages to
  SnapshotId/EpochId, retention expectations.
- Guidance for integrating with publication gates to prevent untrusted porcelain
  edits from polluting projections.

## Threat Model (draft)

- Local-only logs: assume single-user trust; focus on input validation +
  provenance stamps (tool/version/actor).
- Shared logs: require authn (identity) and authz (allowed event types by role);
  untrusted clients sandboxed via dry-run/preview only.
- Attack surfaces: malformed events (invalid chunk overlaps, chunk_id reuse),
  spoofed provenance, replay/duplication, LLM-sourced edits without review.

## Validation / Rejection (draft)

- All porcelain submissions MUST pass schema validation (event schema +
  chunk/reason validation). Reject same-role overlaps, chunk_id reuse, missing
  semantic_role, missing provenance.
- Enforce provenance fields: `actor`, `tool`, `version`, `source`, and optional
  `session` for audit; reject or quarantine events without them.
- Tie validation to recompute gate: batches that fail stay out of the
  append-only log; surface errors with event ids + reasons.
- Optional quarantine path: log rejected events to an audit trail without
  applying to the main log. Recompute helper/CLI supports `--quarantine` plus
  allowlists for actor/tool to enforce trust at the boundary.

## Audit / Traceability (draft)

- Every applied event records `SnapshotId`/`EpochId` context, actor identity,
  and porcelain client info (tool/version/session).
- Keep replayable audit of validation failures and operator “force apply”
  actions.
- Publication gates MUST refuse artifacts derived from untrusted or invalid
  porcelain batches; record decision metadata.

## Status

- closed
  - Trust boundary enforced in porcelain API and recompute gate: provenance
    (`actor`, `metadata.tool/version`) required; same-role overlaps, chunk_id
    reuse, and malformed batches are rejected; quarantine path records failures.
  - Allowlists (`allowed_actors`, `allowed_tools`) and `quarantine` are wired
    through `emit_and_recompute`, CLI, and TUI env knobs; preview mode provides
    sandboxed evaluation for untrusted clients.
  - Applied batches return snapshot/epoch for audit; status surfaces porcelain
    errors in TUI; further authz hardening can extend the same boundary as
    multi-user scenarios arise.

## Exit Criteria

- Documented trust boundary that references interactive porcelain contract and
  recompute gate.
- Validation/audit expectations captured for both local and shared log
  scenarios.
- Publication gate guidance updated to filter or quarantine untrusted porcelain
  edits before projection reload.
