# Source-Tree Affordance Contract (Crosswalk)

Purpose: state source-tree affordances independent of implementation so existing
specs and behaviors can be evaluated for gaps and misalignment.

This is an affordance definition, not a task list or a design for mechanics.

## 1. Source-Tree Role (Normative Statement)

Source-tree is a universal carrier projection with best-effort, high
intelligibility.

Clarifications:

- Universal: every node type must be representable in the source-tree
  materialization.
- Best-effort: representation quality may vary, but omission is forbidden.
- High intelligibility: native tools should be able to consume outputs without
  Rhizome-specific extraction.

## 1.1 Terminology Linkage (Context)

This contract aligns with existing terminology:

- P_s: the source-tree rendering/lift pair defined as globally complete and
  intent-bearing in `docs/design/semantic_assumptions.md`.
- S_s: the source-tree surface state for P_s, where absence is meaningful.
- S^c: the complete projection role governed by
  `docs/design/workspace_synchrony_invariant.md`, which currently maps to the
  source-tree surface.

These links are clarifying references, not additional requirements.

## 2. Required Affordances (Authoritative)

A1 — Totality

- Every node emitted by the event system must appear in source-tree
  materialization.
- No node type may exist only in the event log or hidden metadata.

A2 — Native Accessibility

- When a node payload has a natural native form (text, image, binary, etc.), it
  must be materialized in that form.
- Opening the file in its native application should work without Rhizome
  tooling.

A3 — Stable, Human-Meaningful Naming

- Files and directories must have deterministic, human-legible names.
- UUIDs may appear only where unavoidable.

A4 — Metadata Adjacency

- Metadata decorates payloads; it does not obscure them.
- Opaque or binary payloads remain raw files, with metadata stored alongside
  (e.g. file.ext + file.ext.meta.yaml).

A5 — Round-Trip Safety

- Materialized content must preserve identity and provenance sufficiently to
  lift back into events without semantic loss.

A6 — Partial Intelligibility Is Acceptable

- Some nodes may materialize awkwardly.
- Awkward is acceptable; invisible or opaque-only is not.

## 3. Explicit Non-Affordances

Source-tree is not required to:

- Present a perfect structural model of the workspace.
- Normalize all node types into a single schema.
- Hide complexity behind opaque blobs.
- Be pleasant for every node type, only honest and usable.

## 4. Crosswalk (Specs, Behaviors, Implementation Notes)

Each affordance is cross-referenced against existing specifications and known
behaviors. Classifications: Satisfied, Partially satisfied, Violated,
Unspecified.

A1 — Totality

- schema/source-tree-projection.md: Requires `projection:source_tree` tagging
  and treats the source-tree surface as authoritative for that projection.
  Status: Violated (explicitly scoped to source_tree-tagged nodes).
- schema/source_tree_conveyance.md: Describes source-tree as a superset
  projection that can retain structure from multiple projections. Status:
  Partially satisfied (intent aligns, but no universal requirement).
- src/rhizome/projection/source_tree.py: `_is_source_tree_node` gates nodes by
  projection hints or `projection:source_tree` tag; untagged nodes are ignored.
  Status: Violated.
- src/rhizome/projection/source_tree_carrier.py: materializes only source-tree
  nodes via `_is_source_tree_node`. Status: Violated.

A2 — Native Accessibility

- schema/source-tree-projection.md: Paired metadata + content files; content
  files have no schema requirements. Status: Partially satisfied (supports
  native file materialization for source_tree nodes, but not universal).
- schema/source_tree_conveyance.md: Emphasizes conveyance, not native forms.
  Status: Unspecified.
- Current behavior: node content is emitted as files for source_tree nodes; no
  guarantee for nodes from other projections. Status: Partially satisfied.

A3 — Stable, Human-Meaningful Naming

- schema/source-tree-projection.md: POSIX workspace-relative paths and anchor
  tuples with deterministic ordering; UUIDs derived from anchor/path. Status:
  Partially satisfied (deterministic naming exists for source_tree nodes, but
  human-legibility is not explicitly required and non-source_tree nodes are
  excluded).
- schema/source_tree_conveyance.md: No naming guidance. Status: Unspecified.

A4 — Metadata Adjacency

- schema/source-tree-projection.md: Paired metadata (`*.meta.yaml`) plus content
  files; projection hints live in metadata. Status: Satisfied (for source_tree
  nodes).
- schema/source_tree_conveyance.md: No adjacency requirement stated. Status:
  Unspecified.

A5 — Round-Trip Safety

- schema/source-tree-projection.md: Defines filesystem → events → reducer →
  snapshot → exporter as a no-op modulo formatting; projection hints preserved.
  Status: Partially satisfied (round-trip for source_tree nodes only).
- schema/source_tree_conveyance.md: Requires P → source-tree → P' without loss
  of representable information. Status: Partially satisfied (conveys intent, but
  not enforced for all nodes).
- Current behavior: planner only emits changes for nodes present in the
  source_tree surface; unprojected nodes are not represented and cannot
  round-trip through source-tree. Status: Violated.

A6 — Partial Intelligibility Is Acceptable

- schema/source-tree-projection.md: Does not require elegance; supports any
  content file formats. Status: Partially satisfied (applies to source_tree
  nodes).
- schema/source_tree_conveyance.md: Accepts incompatibilities preserved as
  structure, not flattened or dropped. Status: Partially satisfied.

## 5. Notes for Spec Alignment

This contract asserts universality as a hard requirement. Existing specs and
code primarily define source-tree as the authoritative surface for nodes already
tagged as `projection:source_tree`, which conflicts with A1 and A5. The
conveyance document hints at superset behavior but stops short of requiring
total representation or native accessibility for all node types.
