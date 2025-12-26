# Complete vs Incomplete Projection Criteria (Concept)

Status: draft design note (informative, non-normative)

## Purpose

Provide a descriptive frame for distinguishing complete vs incomplete projection
surfaces without introducing enforcement rules or changing invariants. This note
exists to align the DPR framing with existing semantic assumptions.

## Anchor statements

From `docs/design/positions/workspace_identity_projections_fidelity.md`:

- "Complete projections provide a full snapshot representation of the workspace
  content."
- "Normally n = 1 at any given time (contingent, not axiomatic)."
- "Incomplete projections are expected to evolve frequently."

From `docs/design/semantic_assumptions.md`:

- "The source-tree projection (Pₛ) is globally complete."
- "Any other projection that achieves the same completeness is equally
  authoritative by construction."

## Descriptive criteria (non-binding)

Complete projection surfaces typically:

- Can render all objects and semantic changes in the workspace domain.
- Are intent-bearing: absence and structural diffs are meaningful.
- Support round-trip without loss of representable information.

Incomplete projection surfaces typically:

- Represent subsets or views of the semantic graph.
- Are not intent-bearing by default; omission can be a surface limit.
- Evolve frequently as views, filters, or partial renderings.

These criteria describe surface characteristics, not authority. A projection's
completeness does not, by itself, confer exclusive authority.

Workspace capability note:

- "Each projection's role is declared (complete vs incomplete), with at least
  one complete projection required for full workspace capability."
- See `docs/design/workspace_synchrony_invariant.md` for the synchrony contract
  applied to complete projections (Sᶜ).

## Open questions

- What indicators should signal completeness in documentation (conceptual
  markers vs. formal declarations)?
- How should a workspace instance convey which projections are complete without
  binding it to a single surface?

## Non-goals

- No changes to projection schemas or reducer behavior.
- No enforcement of "single complete projection" rules.
- No selection of canonical projection formats.
