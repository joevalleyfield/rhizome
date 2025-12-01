# Task: v0.8 Minimal Viewer — Completed

## Summary

Delivered a read-only viewer CLI that renders graphs, events, and bundles with
deterministic text or DOT output. Entry point: `python -m rhizome.tools.viewer`
for graph/event/bundle views backed by logs or snapshots.

## What landed

- Viewer helpers for events, bundles, and bundle subgraphs with sorted output.
- CLI commands:
  - `graph --log|--snapshot --format text|dot`
  - `events --log`
  - `bundle --bundle [--log|--snapshot] --format text|dot` (subgraph when source
    provided).
- Docs: README update + `docs/viewer.md` usage.

## Tests

- Behave: viewer feature covers graph (text/DOT), events, and bundle outputs.
- Pytest: helper unit tests and CLI smoke tests against fixture logs/bundles.
