# Viewer Surface (v0.8)

The Viewer is the primary read-only interface to reducer-derived Rhizome state.
It materializes deterministic representations of nodes, edges, events, bundles,
and snapshots. All higher-level tooling (UI, notebooks, multi-agent editors)
builds on this surface.

## Role and guarantees

- **Deterministic:** Uses the canonical reducer; outputs are stably ordered for
  diffs and fixtures.
- **Read-only:** Never mutates logs, snapshots, or bundles.
- **Canonical inputs:** Accepts an event log (`--log`) or snapshot
  (`--snapshot`) for graph materialization; bundle views may combine both.
- **Format-stable:** Text and DOT are guaranteed; JSON is available for notebook
  interop and downstream tooling.

## Verbs (contract)

- **graph** — Materialize a full graph from a log or snapshot.
  - Required: `--log .rhizome/events/events.jsonl` **or**
    `--snapshot snapshot.json`
  - Formats: `--format text|dot|json`
  - Filters: `--cells-only` limits to notebook cells; `--show-cell-outputs`
    surfaces output types inline in text mode.
- **events** — Emit canonical events in deterministic order.
  - Required: `--log .rhizome/events/events.jsonl`
  - Formats: `--format text|json` (text is default)
- **bundle** — Render bundle contents; optionally materialize as a subgraph.
  - Required: `--bundle bundle.yaml`
  - Optional: `--log .rhizome/events/events.jsonl` **or**
    `--snapshot snapshot.json` to render bundle nodes/edges as DOT/text/JSON
  - Formats: `--format text|dot|json`
- **snapshot** (scoped for v0.8) — Dump snapshot structure via
  `graph --snapshot` for now; dedicated diffing lands in v0.9.

Future extensions (not yet in v0.8): nodes/edges lenses, snapshot diff,
time-sliced graphs, bundle provenance, annotation lenses.

## Inputs and materialization

- `--log`: Event log JSONL; reducer guarantees deterministic graph state.
- `--snapshot`: Frozen snapshot JSON; treated as canonical reducer state.
- `--bundle`: Bundle definition; maps to nodes/edges/events and can be rendered
  as a subgraph when paired with log or snapshot.

## Output formats

- **text:** Stable, diffable, fixture-friendly.
- **dot:** Graphviz-equivalent with stable ordering for full graphs or bundle
  subgraphs.
- **json:** Structured output for notebooks and programmatic consumers.
- **Cells:** Notebook cells appear as `annotation` nodes with
  `body.format: cell` (language, source, outputs) rendered in text/JSON and
  boxed in DOT; ordering remains deterministic.

## Invariants

- Stable ordering for events, nodes, and edges.
- DOT/text surfaces respect reducer invariants; no hidden nodes/edges.
- Bundle renders are restricted to bundle members and require graph source for
  subgraphs.
- Failure to provide a required input produces a clear, non-mutating error.

## Canonical usage (v0.8)

- Graph from log:

  ```bash
  python -m rhizome.tools.viewer graph \
    --log .rhizome/events/events.jsonl \
    --format text
  ```

- Graph from snapshot:  
  `python -m rhizome.tools.viewer graph --snapshot snapshot.json --format dot`
- Events:  
  `python -m rhizome.tools.viewer events --log .rhizome/events/events.jsonl`
- Bundle (structure only):  
  `python -m rhizome.tools.viewer bundle --bundle bundle.yaml`
- Bundle as subgraph (requires source state):  
  `python -m rhizome.tools.viewer bundle --bundle bundle.yaml`. Add
  `--snapshot snapshot.json --format dot` when source state must be provided.

Keep this surface stable as porcelain, notebook adapters, and multi-agent
editors layer on top. When new reducers land, extend the viewer first so every
state change remains observable and deterministic.
