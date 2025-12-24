# Conflicts Schema Concept Document

- Category: docs / schema
- Purpose: define conflicts as first-class semantic objects without policy
- Horizon: schema-level concept clarification
- Outputs: `schema/conflicts.md`
- Success signal: conflicts are legible as durable structure without policy

## Goal

Define conflicts as durable semantic objects that arise from operations and are
preserved as structure rather than treated as errors or temporary states.

## Scope

- conflict identity and provenance
- conflicts as conveyable structure across projections
- persistence independent of projection shapes
- resolution as an operation (described without policy)

## Explicit Non-Goals

- no resolution strategies
- no UI affordances
- no automatic gating behavior
- no new APIs, schemas, commands, or code changes

## Cross-Checking Guidance

Target items in `tmp/crosswalk_v2.md`:

- Missing Surfaces: A5.1/A5.2/A5.3 (no conflict object schema)
- Missing Surfaces: A6.1/A6.2/A6.3 (no resolution operation framing)
- Missing Surfaces: A7.3 (no conflict-as-residue framing)

## Intended Output

- `schema/conflicts.md`

## Lifecycle

- state: closed
- progress: 2025-12-23 - task opened
- progress: 2025-12-23 - documented conflicts concept
