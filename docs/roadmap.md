# Roadmap

This roadmap captures the milestone-level progression of Rhizome.  
It is intentionally sparse and non-linear: individual arcs are defined in
`docs/tasks/open` and may proceed in parallel.

---

## v0 — Representation (complete enough to build on)

- Canonical node format
- Parser + validator (`load_node`, `dump_node`)
- Definition / instance / annotation distinctions

## v0.1 — Backbone Graph

- Instance-node resolution
- Graph-level semantic DAG validation
- Typed edges (semantic / annotation / layout)

## v0.2 — Event Layer

- Event schema (v0)
- Reasoning bus MVP (append + replay)
- Reducers → Backbone Graph

## v0.3 — Tools

- CLI: append / replay / inspect (early)
- Snapshotting foundations
- Minimal viewer stub (read-only)

## v0.4 — Integration Spine (early, not UI)

- Layout and annotation conventions
- ID stability decisions
- Module structure for future notebook integration

## v0.5 — Flow Instantiation Loop

- Structured spec → instance nodes → semantic edges
- Event emission (`node_created`, `edge_created`)
- Deterministic graph materialization
- Small “flow” example as the first end-to-end loop

## v0.6 — Bundles as First-Class Units

- Bundle format (non-canonical)
- Bundle boundaries + scopes
- Bundle replay (event sublogs)
- Bundle → Graph projection (explicit acceptance)
  - Fixtures + tests cover sublog replay and viewer output

## v0.7 — Markdown ⇄ Bundle Layer + Porcelain Contract Hardening

- Markdown importer → structural bundle proposals (headings, links, frontmatter).
- Bundle acceptance (atomic validation + event emission) becomes the canonical
  multi-node mutation path.
- Porcelain layer is tightened to align with architectural invariants:
  - `edit` emits `node_updated` and rewrites YAML deterministically.
  - `link` enforces semantic DAG constraints prior to event emission.
  - `bundle apply` is removed or re-bound to acceptance semantics (no partial mutation).
  - Porcelain verbs split cleanly from tool commands; contract updated accordingly.
- Export path reconstructs Markdown deterministically from bundle slices.
- Round-trip: Markdown → Bundle Proposal → Accept → Events → Snapshot → Markdown
  becomes stable, test-covered, and authoritative for authoring workflows.

## v0.8 — Minimal Viewer

- Purely read-only view of:
  - nodes
  - edges
  - events
  - bundles
- No UI commitments; text, SVG, ASCII, or DOT acceptable

## v0.9 — Notebook Bridge (non-linear cell semantics)

- Cell ↔ Bundle mapping
- Canonical event emission from cell edits
- Deterministic replay for notebook sessions
- No UI polish; focus on semantics and structure

---

# Beyond v1.0

The system becomes a durable thinking environment:

- multi-agent editing
- policy layers
- provenance trails
- temporal graph queries
- semantic compilers and executable graphs
- richer bundle lifecycles
