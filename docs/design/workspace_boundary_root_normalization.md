# Workspace Boundary Root Normalization (Concept)

Status: draft design note (informative, non-normative)

## Purpose

Describe a boundary-relative root normalization strategy that prevents
relative-vs-absolute mismatches without introducing host-path coupling into
identity or projection metadata. This note anchors future mechanical work
without prescribing implementation details.

## Anchor statements

From `docs/design/positions/workspace_identity_projections_fidelity.md`:

- "Path-stable or host-stable identity." (listed under non-guarantees)

From `schema/workspace-root.md`:

- "The workspace root is an explicit marker that declares jurisdiction over a
  filesystem tree."

From `docs/design/workspace_configuration_projection_declaration.md`:

- "Workspace configuration is the set of environmental facts" and "Configuration
  can change without implying a semantic change."

## Problem framing

Boundary enforcement compares workspace roots to prevent cross-jurisdiction
operations. When roots are represented as raw paths, equivalent boundaries may
compare unequal (for example, `.` vs an absolute path), causing refusals that do
not reflect actual boundary crossings.

A normalization rule is needed to make boundary comparisons portable and
boundary-relative while avoiding host-specific absolute paths in identity
semantics.

## Conceptual strategy (non-binding)

- Treat the boundary marker as the canonical anchor for jurisdiction.
- Represent boundary identity relative to that marker rather than the host path.
- Normalize root comparisons by converting inputs to a boundary-relative form
  before equality checks.

This strategy maintains boundary integrity while avoiding absolute-path coupling
in identity-sensitive logic.

## Open questions

- Should the boundary-relative form be an opaque token, a normalized relative
  path, or a structured tuple?
- How should nested workspace roots be represented to preserve jurisdiction
  ordering without host paths?
- Which layers (resolution, porcelain, projection tooling) should normalize the
  boundary comparison?

## Non-goals

- No definition of the actual normalization algorithm.
- No changes to event schemas, projection identity, or CLI behavior.
