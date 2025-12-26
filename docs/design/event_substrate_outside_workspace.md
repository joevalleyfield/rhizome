# Event Substrate Outside Workspace (Question Framing)

Status: draft question note (informative, non-normative)

## Purpose

Frame the open question of whether event-only substrates should exist outside a
workspace context, and how such a stance would relate to boundary semantics and
projection eligibility. This is a question framing, not a decision.

## Anchor statements

From `docs/design/positions/workspace_identity_projections_fidelity.md`:

- "Whether event-only substrates should ever exist outside a workspace context."

From `schema/workspace-root.md`:

- "Jurisdiction is explicit; absence of a workspace root means no canonical
  authority applies to the directory tree."

## Framing options (non-binding)

- **No outside substrates:** Treat the workspace boundary as a prerequisite for
  any canonical event substrate. Events outside a boundary are non-canonical or
  diagnostic-only.
- **Allow outside substrates:** Permit event substrates to exist without a
  workspace root, but restrict canonical meaning until a projection declaration
  and boundary are established.
- **Contextual allowance:** Permit outside substrates only for specific tooling
  contexts (e.g., temporary buffers), with explicit non-canonical labeling.

## Implications to consider

- How boundary refusal and import semantics should communicate substrate status.
- Whether projection eligibility can be meaningful without jurisdiction.
- How portability and stewardship are represented when no boundary exists.

## Non-goals

- No policy decision or enforcement rules.
- No tooling, CLI, or storage mechanics.
