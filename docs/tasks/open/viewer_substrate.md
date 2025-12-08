# Viewer Substrate

Category: Viewer / Interaction Framework Depends on: snapshot/viewer tooling
Supersedes: interactive_viewer.md Enables: task-graph lens, capability lattice
lens, identity graph lens, bundle structure lens, notebook cell lens,
conversation lens

Goal Build a reusable viewer substrate (TUI-first) that loads static snapshots
or connects live to the reducer, exposes a common navigation loop, focus/cursor
model, deterministic ordering, filter plumbing, and detail-pane contract. Lenses
plug into this substrate to render specific graph/bundle shapes without
re-implementing input adapters or keyboard grammar.

Deliverables

- Input adapters: snapshot loader, bundle loader, live reducer connector with a
  mode toggle (`static` vs `live`).
- Navigation + focus model: explicit state machine for node/edge focus, stable
  cursor semantics, and predictable transitions.
- Deterministic ordering contract: shared sort helpers so lenses can rely on
  stable node/edge order; document default sort (e.g., lexical id) and how
  lenses can override.
- Filter plumbing: typed filters (node/edge kinds, provenance tags) with a
  shared toggle UX; lens hooks to register filter options.
- Detail-pane contract: schema-aware rendering surface that lenses populate with
  sections (identity, anchors, provenance, metadata) without reinventing layout.
- Keyboard grammar: shared bindings for movement, filter toggles, detail pane,
  and lens switching; documented for reuse.
- Tests: fixture-driven snapshot load, navigation loop, filter toggles, and
  detail-pane rendering using a minimal generic graph to avoid lens-specific
  coupling.

Exit Criteria Running a single command (e.g.,
`python -m rhizome.tools.viewer --snapshot artifacts/task-graph.json`) mounts
the substrate, loads a snapshot, and exposes navigation/filter/detail primitives
that lenses can consume; lens wiring lives elsewhere.

Progress

- Substrate scaffolding added: snapshot/log sources, deterministic sort helper,
  navigation cursor, and toggle filters with pytest coverage; TUI now consumes
  the shared frame loader.
- Filters now expose labeled descriptors with include/exclude modes for lens
  wiring and are toggled in the TUI (1/2/3) with status display.
- Bundle adapter added: bundle-scoped graph source wraps log/snapshot sources
  and the TUI accepts `--bundle` to render subsets without lens changes.
- Focus/detail contract partially wired: structured detail docs supported by
  substrate and consumed by the TUI, identity projection emits structured
  sections.
- Focus cycling (tab) hooked up; TUI rebuilds the view graph when filters
  change.
- Lens registry now exposes metadata/descriptors and supports dynamic lens
  insertion for overlays/help.
- Live adapter added: reducer-backed GraphSource for live mode with periodic
  refresh support alongside snapshots/logs/bundles.
- Filter/keyboard grammar broadened: filters hotkeys now span 1-9 and work
  with registry-provided descriptors for overlay/help surfaces; overlay now
  groups filters by lens-defined group labels.
- Keyboard overlay polished: help overlay now groups bindings by area
  (navigation, focus, filters, projections) with overlay tips.
- Lens help hooks added: projections can inject lens notes into the help overlay.
- Status now reflects mode (static/live) with last refresh time for live sources.
- Still to extract: any remaining live-mode niceties (backoff/reconnect) and
  future lens registration hooks as lenses grow.
