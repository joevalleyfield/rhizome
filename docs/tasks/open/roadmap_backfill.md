# Task: Roadmap Backfill (v0.1–v0.3 Audit)

## Goal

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
      beyond `simple_flow`.
    - Short ID policy note (will be addressed by v0.4 Integration Spine doc).

- **v0.2 — Event Layer (partially done)**
  - Covered:
    - Event schema v0 (`schema/event.md`) and hash-chain rules.
    - Event log + replay (`src/rhizome/event_log.py`) with CLI wrapper and
      tests (`tests/bus/`, `tests/cli/`, `features/`).
    - Reducer wiring in `src/rhizome/graph.py` applying events to
      `BackboneGraph`.
  - Gaps:
    - **Now added:** Reducer/validation doc (`schema/reducer.md`) describing DAG
      checks and meta-event handling.
    - Golden JSONL fixtures under `tests/data/events/` for replay determinism.
    - Snapshotting foundations are deferred to v0.3 but should be noted as
      pending here.

- **v0.3 — Tools (not fully documented/implemented)**
  - Covered:
    - Event log CLI (`python -m rhizome.tools.event_log append/replay`).
  - Gaps:
    - CLI stubs for `inspect` and graph/view printouts.
    - Snapshotting foundations (JSON snapshot of `BackboneGraph` + tests).
    - Minimal viewer stub (text/DOT) can live under v0.3 until v0.8 replaces
      it:
      - `rhizome.view` functions: `view_graph`, `view_events`, `view_bundle`
        (text-first).
      - CLI entry point to dump views from a log or snapshot.

## Next Actions

1) Add reducer/validation doc next to `schema/ARCHITECTURE.md` covering event
   application semantics and DAG enforcement (v0.2 gap).
2) Create golden event fixture logs in `tests/data/events/` with pytest that
   replays into a known `BackboneGraph`.
3) Implement lightweight viewer/snapshot CLI for v0.3:
   - Serialize `BackboneGraph` to JSON (`snapshot save`, `snapshot load`).
   - Text/DOT view output.
4) Flesh out a couple more instance/annotation fixtures to round out v0.1.

## Validation

- Markdownlint on new docs.
- Pytest:
  - Replay golden logs → expected graph snapshot.
  - Snapshot load/save round-trip.
  - Viewer output deterministic text for a small fixture graph.
