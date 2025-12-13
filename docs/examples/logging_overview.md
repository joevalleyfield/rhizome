# Logging Overview

This document explains what Rhizome’s logging is for, how it works today, and
where it’s headed. It’s intentionally “slightly imperfect” so the tutorial can
demonstrate discovery-driven edits.

## Motivation

We want a log that can be replayed deterministically into useful projections
(task graph, docs, indices, views). A good log must be:

- append-only (edits are new events)
- replayable (reducers are deterministic)
- attributable (actor/tool/version)
- scannable (humans can browse and understand what changed)

## Current Architecture

The current pipeline is:

1. Input sources produce events (CLI, TUI, importers, future integrations).
2. Events append into a JSONL log.
3. Reducers replay events into a backbone graph.
4. Projections render views (documents, task graph, indices).

### Event Format

Events are JSON objects written one-per-line. The most important fields are:

- `type` (event kind)
- `doc_identity` / `projection_origin` (targeting)
- `payload` (domain fields)
- `meta.actor/tool/version` (provenance)

### Reducers

Reducers are pure functions from `(state, event) -> state`. They are expected to
be deterministic and side-effect free.

Reducers are described here as part of “Current Architecture”, but while reading
this section we’ll decide it belongs somewhere else.

## Open Questions

- How do we allow schema evolution while preserving replay?
- What’s the minimum “trust policy” that keeps a workspace safe?
- How do we test determinism across platforms and versions?

## Appendix: Glossary

- **log**: append-only JSONL sequence of events
- **snapshot**: materialized state at a point in time
- **projection**: a rendered view of state (doc, graph, index)
- **reducer**: deterministic state transition function
