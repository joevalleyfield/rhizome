# Rhizome Implementation Status

This document tracks the current implementation surface of the Rhizome
prototype, aligned with the architecture and roadmap docs.

It is intentionally high-level and code-agnostic so other agents (and humans)
can quickly see what exists, what is wired together, and which MVPs are next.

---

## 1. Schema and Documentation

- **Architecture**
  - `schema/ARCHITECTURE.md` – overall system layers and data flow.
  - `docs/roadmap.md` – v0.x roadmap (representation → graph → events → tools).

- **Core Schemas (v0)**
  - `schema/node.md` – canonical Node schema (definition/instance/annotation).
  - `schema/edge.md` – Edge schema (semantic/annotation/layout/meta layers).
  - `schema/event.md` – Event schema (append-only, hash-chained log).
  - `schema/reducer.md` – reducer invariants (event handling, semantic DAG).
  - `docs/node_format.md` – earlier sketch of node structure.

- **Heuristics / Parsing (design)**
  - `docs/parsing_and_heuristics.md` – outlines how importers like Pandoc/AST
    should propose structure without mutating canonical state.

---

## 2. Core Python Library

All code lives under `src/` and is importable as the `rhizome` package.

- **Event Log / Reasoning Bus**
  - Module: `rhizome.event_log`
  - Provides a minimal event log conforming to `schema/event.md`:
    - `EventLogEntry` – in-memory event envelope (id, ts, type, actor,
      context, prev, hash, payload).
    - `append_events(path, events)` – appends events to a JSONL log, assigns
      `prev` and `hash` using a canonical JSON serialization and SHA-256.
    - `replay_events(path)` – streams events from a JSONL log, verifying hash
      chain integrity (`prev` and `hash`).

- **Node Loader / Validator**
  - Module: `rhizome.nodes`
  - Implements Schema v0 node handling:
    - Dataclasses for `Node`, `Port`, `SemanticSection`, `BodySection`,
      `MetaSection`, and embedded `SemanticEdge`.
    - `load_node(path)` – parses YAML node files and enforces the structure
      described in `schema/node.md`.
    - `dump_node(node, path)` – writes a `Node` back to canonical YAML,
      preserving `body.content` and key ordering.
    - `NodeValidationError` – raised for schema violations.
  - Used directly against real examples in `examples/simple_flow/*.yaml` and
    for round-trip tests.

- **Backbone Graph + Reducer**
  - Module: `rhizome.graph`
  - In-memory graph representation and event reducer:
    - `BackboneGraph` – holds `nodes` and `edges` keyed by id.
    - `GraphEdge` – in-memory edge (id, type, from_id, to_id, role?).
    - `_ensure_no_semantic_cycle` – enforces the semantic DAG constraint when
      adding `type: semantic` edges.
    - `apply_event(graph, event)` – applies Schema v0 events:
      - `node_created`, `node_updated`, `node_deleted`.
      - `edge_created`, `edge_deleted`.
      - Treats `meta_attached` / `meta_detached` as graph-level no-ops for now.
    - `reduce_events(graph, events)` – folds a sequence of events into a
      `BackboneGraph`.

- **Flow Instantiation Loop**
  - Module: `rhizome.flows.simple_flow`
  - `build_flow(spec_path, output_dir)`:
    - Loads a YAML flow spec.
    - Generates instance nodes and semantic edges.
    - Emits deterministic `node_created` / `edge_created` events to JSONL.
    - Persists generated instance YAMLs for inspection.

- **Snapshots and Viewer**
  - Module: `rhizome.snapshot`
    - `save_snapshot(graph, path)` / `load_snapshot(path)` for deterministic
      JSON snapshots of `BackboneGraph`.
  - Module: `rhizome.view`
    - `view_graph(graph)` renders a deterministic text summary.
  - CLI: `python -m rhizome.tools.snapshot`
    - `save --log events.jsonl --out snapshot.json`
    - `view --log events.jsonl` or `view --snapshot snapshot.json`

---

## 3. CLI Tools

- **Event Log CLI (first outward-facing tool)**
  - Package: `rhizome.tools`
  - Module: `rhizome.tools.event_log`
  - Exposed via:
    - `python -m rhizome.tools.event_log append --log events.jsonl`
      - Reads a single JSON event from stdin and appends it to the log.
    - `python -m rhizome.tools.event_log replay --log events.jsonl`
      - Replays the log and prints each event as JSON on stdout.
  - Documented in `README.md` under **Event Log CLI (Early)**.

---

## 4. Examples

- **Simple Flow Nodes** (`examples/simple_flow/`)
  - `compute_velocity.yaml`
    - `type: definition` with a small Python function body.
  - `user_story.yaml`
    - Conceptual `definition` that represents a user-story template.
  - `sequence_operator.yaml`
    - Structural `definition` describing a `sequence` combinator that
      conceptually encodes `first → second` without executable code.
  - `graph.md`
    - Narrative placeholder describing how these definitions might compose into
      a flow.

These examples currently serve as fixtures for the node loader and as seeds
for future structural composition experiments.

---

## 5. Tests and Local CI

- **Pytest Unit Tests** (under `tests/`)
  - Event log tests:
    - Round-trip append + replay.
    - Hash-chain and hash-mismatch detection.
  - Node loader tests:
    - Loading `examples/simple_flow/compute_velocity.yaml` via `load_node`.
    - Ensuring missing sections raise `NodeValidationError`.
  - Graph reducer tests:
    - Node lifecycle via `node_created` → `node_updated` → `node_deleted`.
    - Semantic cycle detection when adding reverse semantic edges.
  - Example node tests:
    - `tests/nodes/test_example_nodes.py` – loads all
      `examples/simple_flow` nodes, checks required structure, and
      asserts deterministic load → dump → load round trips.
  - CLI tests:
    - `tests/cli/test_event_log_cli.py` – drives the CLI via
      `python -m rhizome.tools.event_log append/replay` and asserts that
      replayed events match what was appended.

- **Behave BDD Tests** (under `features/`)
  - `features/event_log.feature`
    - Scenario: append two events to the log and replay them in order.
  - `features/event_log_cli.feature`
    - Scenario: append an event via the CLI and replay it via the CLI.
  - `features/flow_instantiation.feature`
    - Scenario: build a flow spec into events and replay to a graph.
  - `features/snapshot_view.feature`
    - Scenario: build a flow, save a snapshot, and view a text summary.
  - Shared environment: `features/environment.py` adds `src/` to `sys.path` so
    Behave can import `rhizome` modules; cleans up generated paths after each
    scenario.

- **Local CI Script**
  - `ci-local.sh`
    - Runs `pytest`, then `behave`, then `npx markdownlint-cli2 README.md schema/**/*.md`.
    - Intended as the "run this before you push" check for local development.

---

## 6. Current Activity / Next MVPs

- **Flow instantiation loop (landed)**
  - `build_flow` produces instance nodes and events from specs; covered by
    Behave and golden event fixtures.
  - Snapshots and text viewer make the loop inspectable (`python -m
    rhizome.tools.snapshot view`).

- **Upcoming: Bundles and Markdown bridge**
  - Implement bundle loader/projection (`docs/tasks/open/bundles.md`).
  - Markdown ↔ bundle heuristics (`docs/tasks/open/markdown_bundle.md`).

- **Infrastructure follow-ups**
  - DOT/text output for viewer to aid CLI inspection.
  - Additional fixtures for annotation/layout edges per `schema/reducer.md`.
