# Task: v0.8 Minimal Viewer

## Summary

Ship a read-only viewer for Rhizome that surfaces nodes, edges, events, and
bundles without UI commitments. Output must be deterministic (sorted), usable in
text or DOT form, and wired through a single CLI entry point.

## Goals / Acceptance Criteria

- Provide a viewer CLI that can ingest:
  - `events.jsonl` (replay → graph → view)
  - `snapshot.json` (load → view)
  - `bundle.yaml` (project → view; explicit about what is shown)
- Support at least `text` and `dot` formats with stable ordering.
- Keep the surface read-only: no mutations, writes, or layout decisions beyond
  current deterministic overlays.
- Document usage in `README.md` (or a linked viewer doc) and align with
  `schema/ARCHITECTURE.md`.

## Non-Goals

- No interactive UI, web server, or canvas rendering.
- No new layout heuristics beyond existing edge/node metadata.
- No acceptance flow changes; bundle acceptance stays as-is.

## Implementation Notes

- Reuse `rhizome.view.view_graph` / `view_graph_dot` for graph rendering.
- Add small helpers to render event lists and bundle contents deterministically
  (sorted by id/ts).
- Expose a CLI under `python -m rhizome.tools.viewer` (or extend snapshot CLI if
  cleaner) with `--format text|dot` and `--source log|snapshot|bundle` flags.
- Ensure DOT output remains compatible with current snapshots/tests.

## Testing

- **Behave**: end-to-end scenario that builds the simple_flow fixture, views it
  via the viewer CLI in `text` and `dot`, and asserts deterministic output.
- **Pytest**: unit tests for viewer helpers (graph, events, bundle) with golden
  strings; CLI smoke test for argument parsing and format dispatch.
- Keep fixtures minimal (reuse existing events/snapshots where possible).

## Dependencies / Follow-ups

- May adjust `docs/status.md` “Next steps” once landed.
- If DOT/text formats diverge from existing `snapshot view`, reconcile in a
  follow-up to avoid duplicate surfaces.
