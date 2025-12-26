# Projection Identity Path Portability Audit

- Category: Audit / Projection Identity
- Depends on: (none)
- Enables: (none)

## Motivation

The DPR explicitly notes there is no guarantee of "path-stable or host-stable
identity" while several projection schemas use path-based anchors. We need an
inventory of where identity depends on paths and whether those paths are
workspace-relative, absolute, or host-specific.

Quoted anchors:

- `docs/design/positions/workspace_identity_projections_fidelity.md`: "Path-
  stable or host-stable identity." (listed under non-guarantees)
- `schema/source-tree-projection.md`: identity anchor uses workspace-relative
  paths.
- `schema/notebook-projection.md`: uses a projection identity contract that
  normalizes paths (audit needed).

## Goal

Audit projection identity rules for path portability and identify any absolute
path coupling or normalization behavior that conflicts with the DPR.

## Deliverables

- A report enumerating projections and their path identity semantics.
- Notes on portability risks and mismatches with the DPR position.
- Suggested follow-up questions (no changes required).

## Acceptance criteria

- The audit is descriptive and references the relevant schema docs.
- No code or schema changes are made in this task.

## Non-goals

- No immediate refactors or new identity rules.
- No changes to event or snapshot identity semantics.
