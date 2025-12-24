# Operation Expression via Projections Schema Concept Document

- Category: docs / schema
- Purpose: clarify operation expression vs projection authority
- Horizon: schema-level concept clarification
- Outputs: `schema/operation_expression.md`
- Success signal: projection expression is separated from operational authority

## Goal

Clarify how operations are discovered, expressed, and invoked through
projections without granting projections semantic authority.

## Scope

- expression vs authority
- partial projections expressing complete operations
- projection as provenance, not ownership

## Explicit Non-Goals

- no projection redesign
- no selection redesign
- no UI parity requirements
- no new APIs, schemas, commands, or code changes

## Cross-Checking Guidance

Target items in `tmp/crosswalk_v2.md`:

- Direct Contradictions: A2.1/A2.3 (surface-scoped selection vs operation
  legitimacy)
- Tension: A2.1/A2.6 (identity implies portability without a description)
- Missing Surfaces: A2.1/A2.2/A2.6 (operation expression and portability)

## Intended Output

- `schema/operation_expression.md`

## Lifecycle

- state: closed
- progress: 2025-12-23 - task opened
- progress: 2025-12-23 - documented operation expression concept
