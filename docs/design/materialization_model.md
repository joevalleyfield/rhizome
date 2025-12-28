# Materialization Model (Derived Results)

Purpose: define the role of materializations as derived, non-authoritative
artifacts that may be persisted for economic reasons.

## Core Properties

- Materializations are derived results, not semantic sources of truth.
- They are persisted to reduce recomputation cost or improve ergonomics.
- They are invalidatable and may be discarded or regenerated.
- They are never sufficient to reconstruct canonical meaning alone.

## Relationship to Canonical State

- Canonical meaning lives in Definitions + events.
- Materializations reference canonical identities but do not replace them.
- Replay must succeed without trusting materializations.

## Non-Goals

- This document does not define storage formats or carriers.
- This document does not define execution or acceptance workflows.
