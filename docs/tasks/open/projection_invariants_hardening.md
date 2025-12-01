# Projection Invariants Hardening (v0.3)

**Status:** Open  
**Tags:** projection, reducer, invariants, bdd, identity  
**Enables:** mixed-projection stability, viewer equivalence, projection identity unification

---

## Summary

The event-mode bridge for conversation projection is now stable, and round-trip Behave coverage is in place for conversation, notebook, source-tree, and mixed projections.  
The missing layer is **projection invariants hardening**: a set of negative fixtures, cross-projection ordering checks, and viewer-equivalence assertions that collectively guarantee the projection contract cannot regress.

This task defines those invariants and introduces BDD + unit scaffolding to enforce them.

---

## Background

- Conversation events now land cleanly through the reducer (`append_message` semantics, projection metadata, deterministic `next` edges).
- JSONL writer and log envelope (`prev`/`hash`) are aligned across conversation, notebook, and source-tree projections.
- Behave feature `projection_roundtrip.feature` covers the happy path, including two mixed scenarios.

What remains untested are:
- invalid conversation fixtures (metadata gaps, non-sequential order, projection-type mutation)
- ordering across projections (conversation↔notebook↔source-tree)
- viewer equivalence (structural vs event-mode snapshots)
- normalization of deterministic identity across all three projections (anchor discipline)

---

## Scope

### 1. Add negative conversation event fixtures
Create files under `tests/data/conversation/invalid_*`:

- Missing `projection_order`
- Non-integer or skipped `projection_order`
- Projection-type mutation mid-stream
- Missing `payload.role` or `payload.content`
- Duplicate `projection_id`
- Invalid JSONL line (whitespace, stray comma, truncated object)

Write unit tests asserting:

- `replay_events` rejects malformed envelopes  
- `reduce_events` rejects schema or metadata violations  
- Snapshot CLI errors cleanly (no tracebacks)

---

### 2. Cross-projection monotonicity tests

Add two Behave scenarios to `projection_roundtrip.feature`:

1. **Notebook → Conversation → Notebook**
   - Start from the conversation fixture.
   - Append notebook events.
   - Append notebook events again with higher timestamps.
   - Assert snapshot view replays the combined log without hash-chain errors and preserves deterministic ordering.

2. **Source-tree ↔ Conversation**
   - Interleave source-tree structural events between conversation append_message events.
   - Assert reducer preserves each projection’s metadata, identity, and order without collision.

Include a small helper to merge logs deterministically (or let tools append in place).

---

### 3. Viewer equivalence checks

Introduce assertions that:

- `snapshot view --bundle` applied to a structural bundle yields the **same ordered node/edge summary** as  
  `snapshot view --log` applied to its event-mode reconstruction.

Add these as unit tests, not just Behave steps, by:

- projecting transcript → structural  
- projecting transcript → events → reduce_events  
- comparing `deterministic_nodes/edges`

This closes the loop on surface equivalence.

---

### 4. Projection identity normalization

Define a minimal shared identity discipline:

- All projections (conversation, notebook, source-tree) must use deterministic `anchor_uuid(<projection_type>, <projection_source>, <local_key>)`.
- Edges must use stable identity derivations (`prev->curr`, `section:<path>`, `next:<order>`).
- No projection may embed ad-hoc UUIDs.

Implement:

- A small `projection_identity.md` doc under `docs/` capturing the contract.
- A smoke test that loads mixed logs and asserts no two projections generate conflicting node IDs.
- A reducer-level guard that raises if the same (type, origin, local_key) combination produces different UUIDs.

---

## Deliverables

- Negative conversation fixtures + tests.
- New mixed-ordering Behave scenarios.
- Viewer equivalence tests (unit-level).
- `projection_identity.md` documenting the unified identity contract.
- Normalization/guards in reducer if required.
- CI green for all round-trip + invariants features.

---

## Acceptance Criteria

- `pytest` passes with new negative tests for replay and reduce.
- `python -m behave features/projection_roundtrip.feature` passes with new scenarios.
- Structural vs event-mode viewer surfaces match for equivalent inputs.
- No projection produces non-deterministic or conflicting UUIDs.
- Mixed logs (conversation/notebook/source-tree) replay cleanly with preserved order.
- All violations produce clean, intentional error messages.

---

## Notes

This task closes the gap between “working projections” and a **stable projection substrate**.  
Once landed, future projections (e.g., semantic lifting of code fences, mermaid blocks, file bundles) inherit an invariant-rich foundation with no special-case handling.