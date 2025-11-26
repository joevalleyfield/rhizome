# Task: Roadmap Backfill (v0.1–v0.3 Audit)

## Status

Completed — remaining fixtures added under `examples/instance_annotation/` to
demonstrate instance/annotation nodes alongside the simple flow definitions.

## Goal (historical)

Ensure roadmap arcs v0.1–v0.3 are fully documented, with clear owners for any
remaining gaps so later arcs are not blocked.

## Current Coverage vs Gaps

- **v0.1 — Representation (mostly done)**
  - Covered:
    - Node schema (`schema/node.md`, `docs/node_format.md`).
    - Parser/validator (`src/rhizome/nodes.py`) and tests (`tests/nodes/`).
    - Definition/instance/annotation distinctions in schema docs.
  - Gaps:
    - Add a couple of canonical instance/annotation fixtures in `examples/`
      beyond `simple_flow`. **Done:** see
      `examples/instance_annotation/velocity_run.yaml` and
      `examples/instance_annotation/velocity_run_note.yaml`.
    - Short ID policy note (will be addressed by v0.4 Integration Spine doc).

- **v0.2 — Event Layer (partially done)**
  - Covered:
    - Event schema v0 (`schema/event.md`) and hash-chain rules.
    - Event log + replay (`src/rhizome/event_log.py`) with CLI wrapper and
      tests (`tests/bus/`, `tests/cli/`, `features/`).
    - Reducer wiring in `src/rhizome/graph.py` applying events to
      `BackboneGraph`.
  - Gaps:
    - **Done:** Reducer/validation doc (`schema/reducer.md`) describing DAG
      checks and meta-event handling.
    - **Done:** Golden JSONL fixture (`tests/data/events/simple_flow.jsonl`) for
      replay determinism.
    - Snapshotting foundations handled in v0.3 (snapshot/viewer CLI + tests).

- **v0.3 — Tools (not fully documented/implemented)**
  - Covered:
    - Event log CLI (`python -m rhizome.tools.event_log append/replay`).
    - Snapshot/save/viewer CLI (`python -m rhizome.tools.snapshot save/view`)
      with text and DOT output.
  - Gaps:
    - Optional: `inspect` entry point (combined view of nodes/edges/events).
    - `view_events`/`view_bundle` helpers if we need bundle projections in CLI.

## Next Actions

None — backfill complete; future ID policy work will land with v0.4 spine docs.

## Validation

- Markdownlint on new docs.
- Pytest:
  - Replay golden logs → expected graph snapshot.
  - Snapshot load/save round-trip.
  - Viewer output deterministic text for a small fixture graph.
