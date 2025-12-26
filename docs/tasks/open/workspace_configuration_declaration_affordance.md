# Workspace Configuration Declaration Affordance

- Category: Workspace / Configuration
- Depends on: (none)
- Enables: (none)

## Motivation

Design decision operationalized: "Workspace configuration is the set of
environmental facts" and "Projection declaration and configuration are workspace
metadata, not events."
(`docs/design/workspace_configuration_projection_declaration.md`)

The system needs a clear, non-event declaration surface so tools can determine
which projections are in scope without treating configuration changes as
semantic history.

## Goal

Provide an affordance to declare workspace configuration as environmental
metadata, separate from events and projections.

## Deliverables

- A workspace configuration model that records declared projections and their
  roles without entering the event log.
- A loader that makes configuration facts available to workspace context
  resolution and projection eligibility checks.
- A minimal validation pass that rejects missing or malformed projection
  declarations with a refusal reason.

## Acceptance criteria

- Tools can read declared projection facts without reading or replaying events.
- Configuration changes do not emit events or alter the event log.
- Missing configuration results in a workspace refusal rather than a silent
  fallback.

## Non-goals

- No CLI or storage layout decisions.
- No attestation or fidelity enforcement.

## Open questions

- Should configuration be a single source of truth or allow layered overrides?
