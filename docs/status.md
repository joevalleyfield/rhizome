# Rhizome Implementation Status

This document tracks the current implementation surface of the Rhizome prototype
and near-term execution focus. It is intentionally high-level and code-agnostic
so other agents (and humans) can quickly see what exists, what is wired
together, and which MVPs are next.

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
- **Source-Tree Projection**
  - `schema/source-tree-projection.md` – node-per-file authoritative surface
    with anchor UUIDs, structural section/next edges, and deterministic event
    emission.
- **Workspace Jurisdiction**
  - `schema/workspace-root.md` – workspace root boundary, jurisdiction
    invariants, and tool behavior outside the boundary.

- **Heuristics / Parsing (design)**
  - `docs/parsing_and_heuristics.md` – outlines how importers like Pandoc/AST
    should propose structure without mutating canonical state.

---

## 2. Core Python Library

All code lives under `src/` and is importable as the `rhizome` package.

- **Event Log / Reasoning Bus**
  - Module: `rhizome.event_log`
  - Provides a minimal event log conforming to `schema/event.md`:
    - `EventLogEntry` – in-memory event envelope (id, ts, type, actor, context,
      prev, hash, payload).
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
  - Used directly against real examples in `examples/simple_flow/*.yaml` and for
    round-trip tests.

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

- **Bundles**
  - Module: `rhizome.bundles`
    - `load_bundle`, `bundle_from_graph`, `bundle_to_event_sublog` to group
      nodes/edges/events and filter logs (provenance / bundle→sublog).
  - Module: `rhizome.layout` (stub)
    - Placeholder for layout overlays and view-only edge helpers.

- **Snapshots and Viewer**
  - Module: `rhizome.snapshot`
    - `save_snapshot(graph, path)` / `load_snapshot(path)` for deterministic
      JSON snapshots of `BackboneGraph`.
  - Module: `rhizome.view`
    - `view_graph(graph)` renders text; `view_graph_dot(graph)` renders DOT;
      JSON renderers for graphs/events/bundles.
  - Deterministic ordering helpers
    - `deterministic_nodes`, `deterministic_edges`, `deterministic_events`
      centralize stable sorting for viewer and fixtures.
  - Identity + canonical serialization
    - `rhizome.canonical_snapshot` computes canonical bytes and
      `SnapshotId`/`EpochId` via deterministic hashing with golden fixtures.
    - `rhizome.snapshot` and `rhizome.view` expose identity-aware snapshot save
      and bundle export helpers; identity metadata is additive and stable.
  - Module: `rhizome.ids`
    - `stable_uuid(namespace, name)` and `random_uuid()` helpers for ID policy.
  - CLI: `python -m rhizome.tools.snapshot`
    - `save --log .rhizome/events/events.jsonl --out snapshot.json`
    - `view --log .rhizome/events/events.jsonl` or
      `view --snapshot snapshot.json`

---

## 3. CLI Tools

- **Event Log CLI (first outward-facing tool)**
  - Package: `rhizome.tools`
  - Module: `rhizome.tools.event_log`
  - Exposed via:
    - `python -m rhizome.tools.event_log append --log .rhizome/events/events.jsonl`
      - Reads a single JSON event from stdin and appends it to the log.
    - `python -m rhizome.tools.event_log replay --log .rhizome/events/events.jsonl`
      - Replays the log and prints each event as JSON on stdout.
  - Documented in `README.md` under **Event Log CLI (Early)**.

- **Flow CLI**
  - Module: `rhizome.tools.flow`
  - `build --spec <spec.yaml> --out <dir>` wraps `build_flow` to produce
    instance artifacts and `events.jsonl`.

- **Snapshot/Viewer CLI**
  - Module: `rhizome.tools.snapshot`
  - `save --log .rhizome/events/events.jsonl --out snapshot.json`
  - `view --log ...` or `--snapshot ...` with `--format text|dot|json`.

- **Viewer CLI (read-only)**
  - Module: `rhizome.tools.viewer`
  - `graph --log .rhizome/events/events.jsonl --format text|dot|json` or
    `--snapshot snapshot.json`.
  - `events --log .rhizome/events/events.jsonl --format text|json`.
- `bundle --bundle bundle.yaml [--log .rhizome/events/events.jsonl|--snapshot snapshot.json]`
  `--format text|dot|json`.
  - Enforces required inputs for bundle DOT/JSON; stable ordering shared with
    reducer-facing helpers.

- **Bundle CLI**
  - Module: `rhizome.tools.bundle`
  - `provenance --bundle bundle.yaml --log .rhizome/events/events.jsonl --out sublog.jsonl`
    (alias: `sublog`).
- **Source-Tree Projection CLI**
  - Module: `rhizome.tools.source_tree`
  - Plans/applies node-per-file changes from `--nodes-dir` into events and
    optional snapshots; dry-run via `--format json|text`, apply via `--apply`.

- **Markdown→Bundle CLI**
  - Module: `rhizome.tools.markdown_bundle`
  - `--md file.md --out bundle.json` to produce bundle proposals (headings,
    outline, TOC, link edges, frontmatter passthrough).
  - Handles nested headings, duplicate heading slugs (deduped), and
    empty-heading files (document-only bundles).
- **Chunker (LSP symbols-first; reasons emitted)**
  - Module: `rhizome.tools.chunker` chunks files deterministically; prefers LSP
    `documentSymbol` spans (default server: marksman), optional folding, then
    heuristic fallbacks. JSON output includes `reasons` per
    `schema/chunk_reason.md`.
  - Fixtures: `tests/data/lsp_symbols/sample_task_doc_symbols.json` → symbol
    spans; `tests/data/chunks/sample_task_doc_symbols.json` (symbol reasons) and
    `tests/data/chunks/sample_task_doc.json` (heuristic reasons). Chunk reason
    task closed (see `docs/tasks/closed/chunk_reason_schema.md`).
- **Porcelain bundle ingestion/export**
  - `python -m rhizome.porcelain.cli bundle accept --proposal proposal.json --apply`
    to validate and materialize bundle proposals into nodes/events (markdown
    bridge Phase 3).
  - `python -m rhizome.porcelain.cli bundle export --bundle bundle.yaml --out exported.md`
    to reconstruct markdown from bundle slices (markdown bridge Phase 4).
- **Porcelain rename/delete**
  - `python -m rhizome.porcelain.cli rename NAME NEW_NAME` rewrites node YAML
    and emits `node_updated`.
  - `python -m rhizome.porcelain.cli delete NAME [--force]` removes node YAML
    and emits `edge_deleted` for incident edges, then `node_deleted`; `--force`
    is required when incident edges are present.
- **Notebook bridge**
  - `session_to_events` emits annotation nodes for cells with `notebook:<id>`
    tags, projection metadata, and `order` hints; it also emits updates,
    deletions, and annotation `next` edges for sequencing. Behave/pytest cover
    sequential links and metadata. CLI wiring:
    `python -m rhizome.tools.notebook_bridge --in notebook.ipynb --log .rhizome/events/events.jsonl`
    `[--prev prev.ipynb]`.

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

These examples currently serve as fixtures for the node loader and as seeds for
future structural composition experiments.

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
    - `tests/nodes/test_example_nodes.py` – loads all `examples/simple_flow`
      nodes, checks required structure, and asserts deterministic load → dump →
      load round trips.
  - CLI tests:
    - `tests/cli/test_event_log_cli.py` – drives the CLI via
      `python -m rhizome.tools.event_log append/replay` and asserts that
      replayed events match what was appended.
  - Snapshot/viewer tests:
    - Snapshot save/load round-trip and viewer output (text/DOT/JSON) using
      golden fixtures under `tests/data/viewer/`.
  - Bundle tests:
    - Bundle load/projection/sublog filtering using golden flow log.
  - Markdown parser tests:
    - Markdown fixture → bundle proposal (headings, links, frontmatter).

- **Behave BDD Tests** (under `features/`)
  - `features/event_log.feature`
    - Scenario: append two events to the log and replay them in order.
  - `features/event_log_cli.feature`
    - Scenario: append an event via the CLI and replay it via the CLI.
  - `features/flow_instantiation.feature`
    - Scenario: build a flow spec into events and replay to a graph.
    - Scenario: build a flow via CLI and replay.
  - `features/snapshot_view.feature`
    - Scenario: build a flow, save a snapshot, and view a text summary.
  - `features/snapshot_view_dot.feature`
    - Scenario: view a snapshot in DOT format.
  - `features/bundle_cli.feature`
    - Scenario: build flow, run bundle provenance CLI, replay filtered log.
  - `features/markdown_bundle.feature`
    - Scenario: run markdown→bundle CLI and validate proposal counts.
  - Shared environment: `features/environment.py` adds `src/` to `sys.path` so
    Behave can import `rhizome` modules; cleans up generated paths after each
    scenario.

- **Local CI Script**
  - `ci-local.sh`
    - Runs `pytest`, then `behave`, then
      `npx markdownlint-cli2 README.md schema/**/*.md`.
    - Intended as the "run this before you push" check for local development.
    - Task graph / capability lattice generation is intentionally manual-only
      until the publication gate is green; see
      `docs/tasks/open/task_graph_publication_gate.md`.
  - `scripts/format-docs.sh`
    - Lints/fixes markdown via `markdownlint-cli2 --fix` and then formats the
      same docs with `prettier --prose-wrap always --print-width 80 --write`.
    - Use this helper when you want to batch reformat `README.md`, `docs/*.md`,
      `docs/**/*.md`, and `schema/**/*.md` before pushing or after markdownlint
      reports fixes.

## Recent Task Projection Changelog

- **Schema foundations:** Captured the task-template and task-instance
  projections as first-class artifacts (`schema/task_template.yaml`,
  `schema/task_instance.yaml`) plus the normalized task-shape grammar
  (`schema/task_shape.yaml`). Updated the associated task briefs
  (`docs/tasks/open/task_shape_projection.md`,
  `docs/tasks/open/task_template_identity.md`,
  `docs/tasks/open/task_instance_projection.md`,
  `docs/tasks/open/task_template_capability_lattice.md`) to reflect the new
  completed schemas and remind follow-on work to rerun
  `npx markdownlint README.md schema/**/*.md`.
- **Grammar-aware template surface:** `src/rhizome/task_templates.py` now loads
  the grammar, slugifies headings, emits canonical `TemplateSection` entries,
  and exposes rich summary metadata that `rhizome.tools.task_templates` uses to
  emit the versioned `artifacts/task-template-catalog.json`. TUI renderers,
  fixtures, and regression tests (`tests/rhizome/tools/test_task_templates.py`,
  `tests/tasks/test_template_projection.py`,
  `tests/rhizome_tui/test_task_template_projection.py`) were updated to consume
  the normalized catalog.
- **Projection wiring:** Task instances and graph projections now carry the
  catalog summary payloads and deterministic metadata via
  `rhizome.task_instance_projection` and `rhizome.task_graph_projection`. The
  loader, exporter, and projection tests ensure templates, capabilities,
  instances, and the `enables`/`depends_on`/`instantiates` edge types exist
  before wiring the viewer surface, and
  `docs/tasks/open/task_instance_projection.md` plus
  `docs/tasks/open/task_graph_projection.md` call out the progress.
- **Pipeline tooling:** Added `python -m rhizome.tools.task_templates`,
  `rhizome.task_instance_generator`, and `rhizome.tools.task_graph` CLIs so the
  curated catalog and DAG artifacts can be regenerated deterministically from
  template/instance roots; regression tests cover the CLI output and its
  required nodes/edges, and docs (e.g.,
  `docs/tasks/open/task_graph_projection.md`) describe the projection pipeline
  for reviewers.
- **Capability schema prep:** Documented `schema/capability.yaml` so capability
  nodes have deterministic ids, descriptions, anchors, and structured `enables`
  metadata; `docs/tasks/open/task_template_capability_lattice.md` notes that the
  capability lattice projection will emit these nodes and why templates must
  link to them.

---

## 6. Current Activity / Next Execution Phases

- **Identity snapshot/epoch arc (closed)**
  - Canonical serialization spec/module/fixtures locked; SnapshotId/EpochId
    surfaced in CLI/TUI/bundle exports with rewrite resolver and guardrails.
  - See `docs/tasks/closed/identity_snapshot_epoch_plan.md` and companions.

- **Publication + provenance gates (open)**
  - Closed: `docs/tasks/closed/task_graph_publication_gate.md` (strict identity
    checks on real corpus; artifacts generated via `ci-local.sh` /
    `scripts/generate-task-artifacts.sh`, still ignored by Git).
  - Identity debugger and identity seeding are closed
    (`docs/tasks/closed/identity_visual_debugger.md`,
    `docs/tasks/closed/task_identity_seeding.md`); strict runs execute in
    `ci-local.sh` against the real corpus artifacts.

- **Semantic chunking + porcelain arc (closed; follow-ups active)**
  - Roadmap closed in `docs/tasks/closed/semantic_chunking_arc.md`; core model
    and pipeline docs in `docs/tasks/closed/chunked_content_model.md` and
    `docs/tasks/closed/semantic_chunking_pipeline.md`.
  - Chunker prefers LSP document symbols (marksman by default) with optional
    folding capture and heuristic fallback; reasons + `semantic_role` emitted
    per `schema/chunk_reason.md`.
  - LSP/lint crosswalk documented (`docs/tasks/closed/lsp_lint_crosswalk.md`);
    sample Marksman + markdownlint diagnostic events in
    `tests/data/diagnostics/marksman_remark_events.json`.
  - Semantic role design note (`docs/chunk_semantic_roles_design.md`) and
    overlap fixtures/tests
    (`tests/data/chunks/sample_overlap_semantic_roles.json`) document
    span-as-attribute and role-based overlap; task closed in
    `docs/tasks/closed/chunk_semantic_roles.md`.
  - Split/join lineage fixtures/tests
    (`tests/data/chunks/sample_split_join_lineage.json`, reducer coverage)
    captured; task closed in `docs/tasks/closed/split_join_provenance.md`.
  - LLM/LSP coherence boundary covered by fixtures/tests
    (`docs/tasks/closed/llm_lsp_coherence_boundary.md`,
    `tests/data/llm_rewrite/sample_task_doc_llm_rewrite.json`,
    `tests/reducer/test_llm_lsp_coherence.py`).
  - Perf gate closed (`docs/tasks/closed/chunk_pipeline_perf_gate.md`); ongoing
    optimization in `docs/tasks/open/chunk_pipeline_perf_followup.md`.
  - Remaining porcelain-facing work focused on recompute orchestration
    broadcast/backpressure; trust boundary, interactive editing contract, and
    TUI porcelain client are closed. Functional tests cover gate preview→apply
    and cross-client reload signals; follow-ups track cross-process reload
    broadcast.

- **Task graphs and bundles**
  - Markdown⇄Bundle pipeline stabilized; identity/task template/graph
    projections refreshed; publication gate pending before auto-regeneration.
- **Document-native TUI revamp (active)**
  - Anchored to `docs/design/interaction_invariants.md` and
    `docs/tutorials/tui_logging_walkthrough.md` with controlling tasks tracked
    in `docs/tasks/open/tui_revamp_arc.md`.
  - Phases 2–6 are now closed (see `docs/tasks/closed/tui_task*.md`); Task 1
    remains open as the guardrail for invariants while projection alignment and
    polish continue.
  - Current surface: lobby-first launch listing discovered docs, heading-based
    document view with inline folding, direct text edits that persist on focus
    changes, palette structural commands (promote/move) that preserve
    subsections, and return-to-lobby caching of edits.
  - Document open now builds a lightweight heading graph for projections while
    keeping the identity lens grounded in the full document text for editing.
  - Pilot-driven tests in `tests/rhizome_tui/test_app.py` cover lobby open,
    reading/folding semantics, palette actions, persistence across a lobby
    round-trip, and the tutorial trace; escape leaves overlays settled and
    pending flags cleared.

Run `ci-local.sh` before publishing (pytest → behave → markdownlint). Regenerate
the curated task artifacts with `scripts/generate-task-artifacts.sh` when you
need fresh catalog or graph exports. For quick doc lint only:
`npx markdownlint README.md schema/**/*.md docs/**/*.md`.

## Assessment / Next Priority

Document-native TUI revamp is the current execution focus; keep Task 1’s
invariant guardrails in place while refining projection alignment and ensuring
the tutorial remains executable end-to-end. Chunking/perf follow-ups and
porcelain trust boundary remain open but secondary; keep artifacts hygienic via
`ci-local.sh` and the identity-checked generation scripts when touching
schema/projection surfaces.
