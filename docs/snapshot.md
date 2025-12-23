# Snapshot Semantics (v0.8½)

Snapshots are immutable, deterministic captures of reducer state. They serve as
the time-machine surface for Rhizome: porcelain can emit them, tools can consume
them, and the viewer treats them as an authoritative read-only source.

## Definition

- **What is captured:** Complete reducer state for the backbone graph (nodes,
  edges, attributes, layout metadata, annotations) at a point in time.
- **Determinism:** Contents and ordering are stable for the same input events;
  snapshots are fixture-friendly.
- **Format:** JSON, structured to align with reducer data structures and viewer
  expectations.

## Lifecycle

- **Emission:** Porcelain and CLIs may write snapshots when directed (e.g.
  `snapshot save --log .rhizome/events/events.jsonl --out snapshot.json`).
  Snapshots are never emitted implicitly.
- **Consumption:** Viewer and tools may load snapshots as an authoritative graph
  source (`--snapshot snapshot.json`). They must not mutate snapshots.
- **Immutability:** Once written, a snapshot is read-only; updates require a new
  file.

## Relationship to bundles

- **Snapshot:** Frozen full-state image of the reducer output at a moment in
  time; independent of bundle scope.
- **Bundle:** Scoped view or proposal describing a subset of nodes/edges/events.
- **Interaction:** A bundle may be rendered against a snapshot to materialize a
  subgraph, but the snapshot remains the authoritative state source.

## Stability guarantees

- Stable ordering for nodes, edges, and events represented in the snapshot.
- Deterministic serialization: same input events → same snapshot bytes (modulo
  file metadata).
- Reducer invariants are preserved; no hidden or implicit state.

## Tooling contract

- **Viewer:** Accepts `--snapshot SNAPSHOT` for `graph` and `bundle` verbs;
  treats the snapshot as canonical state. Errors when missing required inputs.
- **Porcelain:** May create snapshots explicitly; must not auto-save without
  user intent. Should log the snapshot path when written.
- **Diffing (v0.9):**
  `python -m rhizome.tools.snapshot diff --a snapA.json --b snapB.json` emits a
  deterministic JSON diff that still records added/removed/changed nodes and
  edges, but now also distinguishes structural changes (via
  `node_structure_changes`/`edge_structure_changes`) from per-field metadata
  deltas (`node_meta_changes`/`edge_meta_changes`). Metadata diffs include
  canonical field paths (e.g., `projection_hints.slug` and edge `projection`
  keys) and always show `before`/`after` values so porcelain tooling can
  highlight exactly which projection tag, tag list, or lineage claim shifted.
  Cell nodes still compare bodies structurally, so execution-history edits
  surface as structure changes rather than metadata noise.

## When to use snapshots

- **Archival / checkpoints:** Preserve graph state at milestones.
- **Testing / fixtures:** Use deterministic snapshots for golden comparisons.
- **Offline analysis:** Load a snapshot without replaying the full event log.
- **Bundle rendering:** Materialize bundle subgraphs without needing the log.

Keep the snapshot contract stable as notebook adapters arrive: notebooks will
rely on snapshot loading for fast open, and on deterministic serialization for
cell provenance.
