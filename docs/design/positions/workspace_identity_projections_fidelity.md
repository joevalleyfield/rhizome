# Design Position Record: Workspace Identity, Projections, and Fidelity

status: active / provisional intent: used for weighing future decisions, not
enforcing behavior

This document records current design commitments. It is not a specification,
command contract, or storage layout. Future changes must either align with or
explicitly revise these positions.

This record is tentative and revisable. It may be promoted (if validated),
superseded, or retired without replacement.

---

## 1. What a Workspace Is

- A workspace is an instance of stewardship over content and provenance.
- A workspace exists only if at least one projection is declared.
- A workspace is defined by the agreement between:
  - an event substrate, and
  - a declared set of projections that interpret it.
- A workspace instance is one valid incarnation of an identity, not the identity
  itself.

## 2. What a Workspace Is Not

- Not equivalent to an event log alone.
- Not identical to any single filesystem layout, DVCS repo, or hash scheme.
- Not a guarantee of perfect attestation, audit completeness, or semantic
  immutability.
- Not bound to a particular projection format or DVCS implementation.

## 3. Role of Projections

- Projections are interpretations, not sources of truth.
- A projection may be complete or incomplete.
- Projections define how content is rendered, not what the content fundamentally
  is.
- Multiple projections may coexist within a workspace.

## 4. Complete vs Incomplete Projections

- Complete projections:
  - Provide a full snapshot representation of the workspace content.
  - Normally n = 1 at any given time (contingent, not axiomatic).
  - May change via explicit reconfiguration or clone-like transformation.
- Incomplete projections:
  - Are expected to evolve frequently.
  - May be added, removed, or modified as part of normal workflow.
  - Carry low identity weight.

## 5. Workspace Configuration vs Event Semantics

- Projection declaration and configuration are workspace metadata, not events.
- Projection existence is not replayed and not part of semantic history.
- Events assume declared projections; they do not create or destroy them.
- Workspace configuration is environmental fact, not semantic fact.

## 6. Stewardship Model (DVCS Analogy)

- Workspace instances claim partial stewardship of an identity.
- Identity lives in content + provenance, not in repos, hashes, or formats.
- Multiple workspaces may steward "the same thing" without being identical.
- Conversion, rewriting, and transformation weaken or strengthen traceability,
  not identity per se.

## 7. Fidelity Principles

- Identity continuity outweighs attestation purity.
- History rewriting is acceptable if important identities remain addressable.
- Projection transformation does not imply identity reset.
- Semantic reinterpretation is not a fidelity failure.
- Information loss is acceptable if it leaves a semantic scar.
- Provenance gaps are normal and may be filled in or elided later.

## 8. What the System Does Not Guarantee

- Perfect audit trails.
- Immutable meaning.
- Complete provenance at all times.
- Path-stable or host-stable identity.
- Automatic prevention of semantic drift.

## 9. Known Tensions / Deferred Questions

- Whether event-only substrates should ever exist outside a workspace context.
- How explicit re-attestation should be surfaced (if at all).
- How much projection change constitutes a "new workspace instance" socially.
- How disclosure of fidelity ambiguity should be represented to users.

---

Intended use: cross-walk against existing invariants, refusal semantics,
projection rules, and workspace initialization logic.
