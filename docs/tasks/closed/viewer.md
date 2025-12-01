# Task: Minimal Viewer (v0.8 Arc)

## Goal

Create the first **read-only viewer** for Rhizome’s graph, nodes, edges, and
bundles.

This viewer can be:

- plain text
- ASCII diagrams
- DOT files
- tiny HTML/SVG
- or a simple Python/TUI

The goal is clarity, not UI polish.

## Why This Matters

- Makes the system “visible”.
- Allows introspection of flows, bundles, and event logs.
- Provides tooling that can hook into later notebook integration.
- Dramatically lowers the barrier for debugging and demos.

## Deliverables

### Viewer Module

`rhizome.view`

Functions:

- `view_graph(graph: BackboneGraph) -> str`
- `view_bundle(bundle: Bundle) -> str`
- `view_events(events: Iterable[EventLogEntry]) -> str`

### Output Style

- Deterministic
- Tree or DAG-like
- Prefer whitespace-only / text-first formats
- Optional: DOT export (`graph.to_dot()`)

### CLI Entry Point (optional)

`python -m rhizome.view graph --log events.jsonl`

### Tests

- pytest:
  - small graph → deterministic text view
  - bundle → view
- behave:
  - Feature: “Viewing a flow shows its structure”

## Non-Goals

- No layout engine
- No interactive UI
- No browser integration yet
