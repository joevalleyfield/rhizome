# Roadmap

This roadmap captures the milestone-level progression of Rhizome. It remains
sparse and non-linear: individual arcs are defined in `docs/tasks/open` and may
proceed in parallel. Identity snapshot/epoch work (canonical serialization,
storage, resolver, UI/CLI/TUI/bundle surfacing) is complete; chunking/pipeline
foundation is landed and current focus is porcelain hardening (recompute gate,
trust boundary, TUI client) plus chunking perf follow-ups.

The key change in this revision is that **the projection/identity/annotation
architecture must be established before any notebook integration work**. The
notebook bridge is now downstream of the projection contract.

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

## v0.3 — Identity + Annotation Contract

Identity becomes the first hard contract that everything else relies on.

- Stable anchor → UUID identity (rename-safe, projection-safe)
- `projection_hints` schema
- Annotation schema (role/state/thread/lineage)
- Node mutation semantics (events → state changes, branch-aware)

## v0.4 — Projection Contract (expanded)

Before any notebook or filesystem projections:

- Deterministic projection interface (load/save/event-handling)
- Projection reversibility rules
- Anchor identity derivation rules (required, projection-aware ordering)
- Mapping rules for surfaces → events → nodes
- Allowed projection metadata + filtering semantics
- Deterministic round‑trip contract

This milestone establishes the foundation for all authoring surfaces.

## v0.55 — Reducer Invariant Enforcement

Reducers enforce the safety rails needed before flows, bundles, or porcelain.

- Lifecycle enforcement (create → update → delete)
- Structural constraints (DAG safety, type-safe edges)
- Identity uniqueness / ID–UUID dual mapping
- Ordering consistency checks
- Projection metadata validation hooks

## v0.6 — Flow Instantiation Loop

- Structured spec → instance nodes → semantic edges
- Event emission (`node_created`, `edge_created`)
- Deterministic graph materialization
- Small “flow” example as the first end‑to‑end loop

## v0.7 — Bundles as First‑Class Units

- Bundle schema and boundaries (non‑canonical)
- Bundle acceptance + validation (event sublogs)
- Bundle → Graph projection (explicit acceptance)
- Fixtures + tests for sublog replay + viewer output

## v0.8 — Markdown Projection + Porcelain Hardening

- Markdown importer → structural bundle proposals (headings, links, frontmatter)
- Bundle acceptance as the canonical multi‑node mutation path (event emission)
- Porcelain aligned with invariants:
  - `edit` emits `node_updated` and rewrites YAML deterministically
  - `link` enforces DAG constraints before event emission
  - `bundle apply` folded into acceptance semantics
- Export path reconstructs Markdown deterministically
- Round‑trip becomes stable and authoritative

## v0.9 — System Consolidation: Identity + Annotation + Projection Foundations

A unifying milestone that establishes the architectural spine for all future
surfaces.

- Identity schema (stable IDs, rename-safe, projection-safe)
- Annotation schema (role/state/thread/lineage/projection-hints)
- Event metadata expansion (source, projection, trigger, runtime)
- Projection contract (reversible, deterministic, branch-aware)
- Reducer merge semantics (branch merges, lineage, node evolution)

This becomes the authoritative contract for all authoring surfaces.

## v0.95 — Chunked Porcelain Editing (in progress)

- Completed: persistent chunk model, deterministic LSP-first segmentation, and
  split/join provenance + conflict policy (see closed chunking arc/pipeline
  tasks).
- Performance gate closed; follow-up optimization tracked in
  `docs/tasks/open/chunk_pipeline_perf_followup.md`.
- Ephemeral AST projection feeding chunk mutation events (no persistent AST).
- Porcelain contract for event-emitting clients (TUI first) with recompute
  orchestration and trust boundary gates. Trust/interactive/TUI porcelain
  tasks are closed; recompute gate is partially landed (gate + reload signals +
  functional tests), with cross-process broadcast/backpressure still open.

## v1.0 — First Full‑Featured Projection (Authoritative Surface)

Rather than prioritizing notebook compatibility, v1.0 delivers the **first
complete, durable, user-facing projection** built on the unified
identity/annotation/projection foundation.

This projection becomes the authoritative authoring surface for Rhizome. It
must:

- be fully reversible (no semantic loss)
- expose all node/edge/event structures cleanly
- support multi-file editing
- round‑trip deterministically
- carry projection hints and annotations without breaking identity
- support branch‑based workflows naturally
- integrate with bundles, Markdown, and event transcripts

The recommended choice—based on our discussions—is:

### The Source‑Tree Projection (Directory of Fragments)

This projection provides:

- a clean, git/JJ‑friendly editing environment
- human‑readable fragments mapped bijectively to nodes
- structural clarity without notebook ordering constraints
- multi‑file composability
- natural integration with bundles and Markdown
- durable, mergeable semantics

If an alternative projection proves superior during implementation, the
milestone still centers on **one projection becoming truly feature‑complete and
authoritative**.

### Notebook Bridge

Notebook support arrives after the platform is structurally complete.

- Cells ↔ nodes via projection contract and stable UUIDs
- Cell identity preserved across reorder/edit/split
- Canonical event emission for cell edits/executions
- Notebook replay semantics (branchable sessions)
- Artifact integration (plots, tables, model outputs)

In our current view, this is likely to land post-1.0.

## Beyond v1.0

The system becomes a durable thinking + execution environment:

- Multi-agent editing
- Policy & provenance layers
- Temporal graph queries
- Semantic compilers & executable graphs
- Federated runtimes with dependency planning
- Richer bundle & projection lifecycles
