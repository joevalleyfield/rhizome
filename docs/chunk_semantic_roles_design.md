# Chunk Semantic Roles: Nesting vs Overlap (Design Note)

- Purpose: separate derivation evidence (`reasons[]`) from semantic intent
  (`semantic_role`) so chunks can nest or overlap without losing identity.
- Identity: chunk identity is content + projection origin; span is an attribute,
  not identity. Do not dedupe on span equality.
- Nesting: prefer explicit containment edges (e.g., section hierarchy) when
  roles align; do not infer solely from byte ranges.
- Overlap: permitted when semantic roles differ (e.g., `section` vs `callout`
  covering the same text). Reject or coalesce duplicates of the same
  `(span, semantic_role)`.
- Projection guidance: emit both `reasons[]` (mechanical evidence with
  provenance) and `semantic_role` (interpretive job). Surface containment vs
  overlap explicitly so reducers/porcelain can reason about structure and
  alternative views.
- Future summaries: attach summaries/compressions to chunk identity (not spans);
  allow multiple summaries per chunk at different abstraction levels.
