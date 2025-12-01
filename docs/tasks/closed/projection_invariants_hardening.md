# Projection Invariants Hardening (v0.3)

**Status:** Closed  
**Tags:** projection, reducer, invariants, bdd, identity  
**Enables:** mixed-projection stability, viewer equivalence, projection identity
unification

---

## Summary

By the time this task closed the event-mode bridge for conversation projection
had already been stable, and round-trip Behave coverage existed for
conversation, notebook, source-tree, and mixed projections.  
Projection invariants hardening was the remaining layer: we introduced negative
fixtures, cross-projection ordering checks, and viewer-equivalence assertions to
ensure the projection contract could not regress.

This work defined those invariants and shipped the necessary BDD and unit
scaffolding to enforce them.

---

## Background

- Conversation events already flowed through the reducer cleanly
  (`append_message` semantics, projection metadata, deterministic `next` edges).
- JSONL writer and log envelope (`prev`/`hash`) aligned across conversation,
  notebook, and source-tree projections.
- Behave feature `projection_roundtrip.feature` covered the happy path,
  including two mixed scenarios.

Remaining gaps were:

- invalid conversation fixtures (metadata gaps, non-sequential order,
  projection-type mutation)
- ordering across projections (conversation↔notebook↔source-tree)
- viewer equivalence (structural vs event-mode snapshots)
- normalization of deterministic identity across all three projections (anchor
  discipline)

---

## Scope

### 1. Added negative conversation event fixtures

Created files under `tests/data/conversation/invalid_*` to capture:

- Missing `projection_order`
- Non-integer or skipped `projection_order`
- Projection-type mutation mid-stream
- Missing `payload.role` or `payload.content`
- Duplicate `projection_id`
- Invalid JSONL lines (whitespace, stray comma, truncated object)

Wrote unit tests to assert:

- `replay_events` rejected malformed envelopes
- `reduce_events` rejected schema or metadata violations
- Snapshot CLI errored cleanly (no tracebacks)

---

### 2. Cross-projection monotonicity tests

Added two Behave scenarios to `projection_roundtrip.feature`:

1. **Notebook → Conversation → Notebook**
   - Started from the conversation fixture.
   - Appended notebook events.
   - Appended notebook events again with higher timestamps.
   - Asserted snapshot view replayed the combined log without hash-chain errors
     and preserved deterministic ordering.

2. **Source-tree ↔ Conversation**
   - Interleaved source-tree structural events between conversation
     append_message events.
   - Asserted reducer preserved each projection’s metadata, identity, and order
     without collision.

Introduced helpers to merge logs deterministically via the existing CLI tooling.

---

### 3. Viewer equivalence checks

Asserted that:

- `snapshot view --bundle` applied to a structural bundle yielded the **same
  ordered node/edge summary** as  
  `snapshot view --log` applied to its event-mode reconstruction.

Implemented these checks as unit tests by:

- projecting transcript → structural
- projecting transcript → events → reduce_events
- comparing `deterministic_nodes/edges`

This closed the loop on surface equivalence for conversation, notebook, and
source-tree projections.

---

### 4. Projection identity normalization

Defined a shared identity discipline:

- All projections (conversation, notebook, source-tree) employed deterministic
  `anchor_uuid(<projection_type>, <projection_source>, <local_key>)`.
- Edges followed stable identity derivations (`prev->curr`, `section:<path>`,
  `next:<order>`).
- No projection embedded ad-hoc UUIDs.

Implemented:

- `projection_identity.md` under `docs/` documenting the contract.
- A smoke test that loaded mixed logs and asserted no two projections produced
  conflicting node IDs.
- A reducer-level guard that raised whenever the same (type, origin, local_key)
  combination tried to emit different UUIDs.

---

## Deliverables

- Negative conversation fixtures + tests.
- New mixed-ordering Behave scenarios.
- Viewer equivalence tests (unit-level for conversation, notebook, source-tree).
- `projection_identity.md` documenting the unified identity contract.
- Normalization/guards in reducer to catch identity conflicts.
- CI green for all round-trip + invariants features.

---

## Acceptance Criteria

- `pytest` passed with the new negative tests for replay and reduce.
- `python -m behave features/projection_roundtrip.feature` passed with the new
  scenarios.
- Structural vs event-mode viewer surfaces matched for equivalent inputs.
- No projection produced non-deterministic or conflicting UUIDs.
- Mixed logs (conversation/notebook/source-tree) replayed cleanly with preserved
  order.
- All violations produced clean, intentional error messages.

---

## Notes

This task closes the gap between “working projections” and a **stable projection
substrate**.  
Once landed, future projections (e.g., semantic lifting of code fences, mermaid
blocks, file bundles) inherit an invariant-rich foundation with no special-case
handling.
