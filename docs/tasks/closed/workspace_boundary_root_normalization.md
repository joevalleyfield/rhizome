# Workspace Boundary Root Normalization (Relative, Portable)

- Category: Enforcement / Workspace
- Depends on: (none)
- Enables: (none)

## Motivation

The DPR states "Path-stable or host-stable identity" is not guaranteed and the
configuration note frames configuration as environmental context rather than
semantic history. We need a portable, boundary-relative normalization rule that
prevents relative-vs-absolute mismatches without baking host paths into identity
or provenance comparisons.

Quoted anchors:

- `docs/design/positions/workspace_identity_projections_fidelity.md`:
  "Path-stable or host-stable identity." (listed under non-guarantees)
- `docs/design/workspace_configuration_projection_declaration.md`: "Workspace
  configuration is the set of environmental facts" and "Configuration can change
  without implying a semantic change."

## Goal

Define and implement a boundary-relative root comparison strategy that resolves
relative/absolute mismatch while preserving portability and identity semantics.

## Deliverables

- Clarified rule for comparing workspace roots (boundary-relative, portable).
- Update `resolve_workspace_context` or its callers to apply the rule.
- Tests that exercise relative vs absolute inputs under the same boundary.
- Doc note in `schema/workspace-root.md` or a nearby design note if required.

## Acceptance criteria

- Boundary comparisons succeed for equivalent roots regardless of path form.
- No absolute-path coupling is introduced into identity or projection metadata.
- Refusal behavior remains deterministic and aligned with
  `schema/workspace-root.md`.

## Non-goals

- No change to event schemas or projection identity rules.
- No new CLI flags or configuration formats.
