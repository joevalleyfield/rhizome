# Boundary Refusal Messaging Context (Concept)

Status: draft design note (informative, non-normative)

## Purpose

Describe how refusal messaging could acknowledge workspace configuration context
without changing enforcement semantics. This is a tone and framing note, not a
command contract.

## Anchor statements

From `docs/design/workspace_configuration_projection_declaration.md`:

- "Workspace configuration is the set of environmental facts that describe how a
  workspace instance is situated and which projections are declared."
- "Projection declaration is the act (or fact) of naming which projection
  surfaces are in scope for a workspace instance."

From `schema/workspace-root.md`:

- "Tools that emit events or claim canonical meaning must refuse to operate
  outside a workspace root."

## Conceptual framing

Refusals can remain grounded in jurisdiction while optionally acknowledging
configuration context. For example, a refusal might distinguish:

- No workspace boundary present.
- Boundary present but no projections declared (if such a state is recognized).
- Boundary present but paths cross different roots.

This framing aims to clarify why the refusal occurred without implying new
permissions or behaviors.

## Non-goals

- No changes to refusal codes, CLI text, or tooling behavior.
- No policy decisions about configuration recognition.
