# Roadmap

This roadmap captures the milestone-level progression of Rhizome. It remains
sparse and non-linear: individual arcs are defined in `docs/tasks/open` and may
proceed in parallel.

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

## v0.3 — Tools

- CLI: append / replay / inspect (early)
- Snapshotting foundations (semantic snapshots, artifact snapshots)
- Minimal viewer stub (read-only)

## v0.4 — Identity + Annotation Contract

This replaces the earlier vague “integration spine” milestone. It formalizes the
core semantics needed before any projection work.

- Stable node identity rules (rename-safe, projection-safe)
- Annotation schema (role/state/thread/projection-hints/lineage)
- Node mutation semantics (events → state changes)
- Identity in branching timelines

## v0.5 — Projection Contract

Before any notebook or filesystem projections:

- Define `Projection` interface (load/save/event-handling)
- Projection reversibility rules
- Mapping rules for surfaces → events → nodes
- Projection filtering (how annotations shape projections)
- Deterministic round‑trip contract

This milestone establishes the foundation for all future authoring surfaces.

## v0.6 — Flow Instantiation Loop

- Structured spec → instance nodes → semantic edges
- Event emission (`node_created`, `edge_created`)
- Deterministic graph materialization
- Small “flow” example as the first end‑to‑end loop

## v0.7 — Bundles as First‑Class Units

- Bundle format (non‑canonical)
- Bundle boundaries + scopes
- Bundle replay (event sublogs)
- Bundle → Graph projection (explicit acceptance)
- Fixtures + tests for sublog replay + viewer output

## v0.8 — Markdown ⇄ Bundle Layer + Porcelain Hardening

- Markdown importer → structural bundle proposals (headings, links, frontmatter)
- Bundle acceptance: atomic validation + event emission as the canonical
  multi‑node mutation path
- Porcelain layer aligned with invariants:
  - `edit` emits `node_updated` and rewrites YAML deterministically
  - `link` enforces DAG constraints before event emission
  - `bundle apply` folded into acceptance semantics
- Export path reconstructs Markdown deterministically
- Round‑trip becomes stable and authoritative

## v0.9 — Consolidation: Identity + Annotation + Projection Foundations

A unifying milestone that establishes the architectural spine for all future
surfaces.

- Identity schema (stable IDs, rename-safe, projection-safe)
- Annotation schema (role/state/thread/lineage/projection-hints)
- Event metadata expansion (source, projection, trigger, runtime)
- Projection contract (reversible, deterministic, branch-aware)
- Reducer merge semantics (branch merges, lineage, node evolution)

This becomes the authoritative contract for all authoring surfaces.

## v0.10 — Multi-Projection Environment (Files, Bundles, Markdown)

A set of concrete projections built on the v0.9 spine.

- Source-tree projection (directory of fragments → events)
- Markdown projection (headings/cells → nodes; deterministic round-trip)
- Bundle projection refinements (acceptance → events → reducer)
- Event transcript projection (conversation/node extraction)
- Projection test matrix (all projections must round-trip and agree on
  semantics)

## v0.11 — Execution Federation Foundations

Cross-language execution becomes structurally supported.

- Runtime snapshot schema (ephemeral rollback state)
- Cross-runtime event families (exec, snapshot, artifact emission)
- Artifact store (content-addressed, Git-compatible)
- Reducer integration for computation (events → node state changes)
- Minimal execution planner (ordered runtime steps, dependency edges)

## v0.12 — Semantic Snapshots + Performance Layer

- Reducer snapshotting (semantic graph checkpointing)
- Projection-level caching
- Artifact snapshot lifecycle
- Branch-specific snapshot inheritance
- Event-log compaction hooks (no mandatory GC yet)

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

The original thought was that we'd define

### Notebook Bridge

Notebook support arrives after the platform is structurally complete.

- Cells ↔ nodes via projection contract
- Cell identity preserved across reorder/edit/split
- Canonical event emission for cell edits/executions
- Notebook replay semantics (branchable sessions)
- Artifact integration (plots, tables, model outputs)

In our current view, this is likely to land post-1.0.

# Beyond v1.0

The system becomes a durable thinking + execution environment:

- Multi-agent editing
- Policy & provenance layers
- Temporal graph queries
- Semantic compilers & executable graphs
- Federated runtimes with dependency planning
- Richer bundle & projection lifecycles

Rhizome becomes a durable thinking environment:

- Multi‑agent editing
- Policy layers
- Provenance trails
- Temporal graph queries
- Semantic compilers + executable graphs
- Richer bundle lifecycles
