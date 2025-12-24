# Authority Language Normalization Plan

This plan records where authority language appears in docs/schema and how it
should be qualified to reflect proof-based authority. It does not change any
behavior.

## Relationship to Semantic Assumptions

Claims of authority are derived, not axiomatic. This document normalizes
language to align with the semantic assumptions defined in
`docs/design/semantic_assumptions.md`.

## Framing

Authority follows responsibility. Responsibility is borne by any surface that
faithfully realizes O. Authority is therefore granted by proof, not by
assertion.

## Allowable authority claims

"Authoritative" may remain only when tied to a derived condition:

- global completeness + intent-bearing diffs (see A1, A3, A5 in
  semantic_assumptions.md)
- lift-domain completeness (P′ can reconstruct ΔO for all relevant changes),
- lossless conveyance guarantees (superset projection coverage), or
- construction constraints (explicit boundary/policy that defines jurisdiction).

## Target list (schema/)

- `schema/source-tree-projection.md` ("authoritative editing surface")
- `schema/conversation-projection.md` ("authoritative mapping")
- `schema/ARCHITECTURE.md` ("authoritative" claims without derivation)
- `schema/canonical_snapshot_serialization.md` ("authority" as declaration)
- `schema/workspace-root.md` ("projection authority")
- `schema/annotation.md` ("authoritative source of annotation state")
- `schema/notebook-projection.md` ("projection identity is authoritative")

## Target list (docs/)

- `docs/viewer.md` ("authoritative read-only interface")
- `docs/snapshot.md` ("authoritative state")
- `docs/roadmap.md` ("authoritative contract/surface" wording)
- `docs/status.md` ("authoritative surface" wording)
- `docs/notebook_semantics.md` (snapshot authority claims)
- `docs/architecture_overview.md` ("authoritative" language without proof)

## Notes

- References above were collected from `tmp/terminology_report.md` and `rg`.
- Updates should convert axioms into derived conditions or remove the claim.
