# Task: Self-Host Bootstrap (Vision-Centered MVP)

## Intent

Anchor Rhizome’s vision at the center of a self-hosted workflow by adapting the
current codebase into a minimal, reliable bootstrap path. This task does not
start from zero: it assembles existing tooling (event log, snapshot,
source-tree projection, porcelain) into a single MVP loop that proves the graph
can live locally and be replayed deterministically.

## Why

Self-hosting is the shortest path to a living graph. The vision only becomes
real once a single-user workflow can initialize a local `.rhizome`, append
events, serialize a canonical snapshot, and replay that snapshot with bounded
cost.

## Current Assets (adapt, don’t restart)

- Event log CLI (`python -m rhizome.tools.event_log`)
- Snapshot tooling (`python -m rhizome.tools.snapshot`)
- Source-tree projection CLI (`python -m rhizome.tools.source_tree`)
- Porcelain CLI (`python -m rhizome.porcelain.cli`)
- Schema + reducers under `src/rhizome/`
- Behave test harness in `features/`

## Acceptance Criteria

- A documented, end-to-end bootstrap path exists using existing tools and code.
- The path creates `.rhizome/` artifacts (events + canonical serialization).
- Replay from the event log produces a deterministic snapshot that matches the
  canonical serialization (identity stable).
- The source-tree surface is the only editing surface; canonical serialization
  remains internal and non-authoritative.
- A Behave scenario proves the loop: init → append → serialize → replay.
- The bootstrap doc covers both dogfood use (this repo) and a generic workspace.

## Non-Goals

- New storage backends.
- UI/TUI.
- Multi-user or networking.

## Depends On

- None (can open immediately).

## Enables

- Vision-driven “mindmap center” demo flow.
- Any projection-first authoring surface work.
