# Workspace Root Enforcement Invariants

These invariants make workspace jurisdiction operational without adding new
semantics beyond `schema/workspace-root.md`.

## Boundary Invariants

- If no workspace root is discoverable, any tool that would emit events or claim
  canonical meaning must refuse to act.
- If a workspace root is present, event emission, canonical projections, and
  provenance enforcement apply only within that root and its descendants.
- When multiple workspace roots exist, the nearest ancestor root defines the
  active jurisdiction for a given path.
- Crossing from one root jurisdiction to another requires an explicit import
  with recorded provenance.
- Read-only inspection of external material is allowed, but it must not be
  attributed canonical meaning or provenance.

## Non-Goals

- No CLI or configuration semantics are defined here.
- No projection, porcelain, identity, authorization, or persistence rules are
  modified beyond the existing policy.
