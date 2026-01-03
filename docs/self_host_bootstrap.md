# Self-Host Bootstrap (MVP Path)

This document defines a minimal, repeatable path to self-host Rhizome using
existing tools. It is intentionally small: the goal is to prove that a local
workspace can carry a durable graph (events + canonical serialization) and
replay it deterministically. The same path applies to dogfooding the Rhizome
repo and to a new workspace.

## Scope

- Uses current CLI tools and projection contracts.
- Keeps editing on the source-tree surface.
- Stores canonical serialization and event log under `.rhizome/`.

## Bootstrap Loop (Generic Workspace)

1. Create a workspace directory and ensure `.rhizome/` exists.
2. Use the source-tree projection to plan/apply changes under a nodes directory.
3. Append events to `.rhizome/events/events.jsonl`.
4. Produce a canonical snapshot and identity from the event log.
5. Replay the event log and confirm the snapshot is deterministic.

## Dogfood Loop (Rhizome Repo)

The same loop applies here, but we treat this repository as the primary source
tree surface. Edits to design docs or tasks become source-tree changes; events
are appended to `.rhizome/events/events.jsonl`; canonical serialization lives
under `.rhizome/` and is never edited directly.

## Expected Artifacts

- `.rhizome/events/events.jsonl`
- `.rhizome/snapshots/<id>.json` (or equivalent canonical snapshot output)

## Invariants

- Source-tree is the only authoring surface.
- Canonical serialization is internal and non-authoritative.
- Replay is deterministic and bounded by canonical serialization.

## Next Steps

- Add a Behave scenario that executes the loop.
- Add any thin CLI glue needed to make the loop single-command friendly.
