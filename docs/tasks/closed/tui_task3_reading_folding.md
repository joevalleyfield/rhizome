# Task 3: Document Reading and Folding Experience

Category: viewer / interaction  
Depends on: docs/tasks/closed/tui_task2_lobby_entry.md  
Enables: docs/tasks/closed/tui_task4_palette_edits.md,
docs/tasks/closed/tui_task5_persistence_exit.md,
docs/tasks/closed/tui_task6_tutorial_trace.md

## Identity

- file_id: tui_task3_reading_folding
- human_title: TUI Reading and Folding
- anchors: `docs/tutorials/tui_logging_walkthrough.md` (Read Naturally),
  `docs/design/interaction_invariants.md`

## Goal

Make reading and folding match the “Read Naturally” portion of the tutorial
while honoring the folding and navigation invariants.

## In-Scope

- Arrow-key navigation with surrounding context retained.
- SPACE toggles visibility only; folding never changes structure or selection.
- Cursor always remains in text; active node inferred from cursor.

## Non-Goals

- Introducing node-selection modes, altering folding to affect structure, or
  adding new navigation metaphors.

## Acceptance

- “Read Naturally” in `docs/tutorials/tui_logging_walkthrough.md` executes
  cleanly.
- Invariants hold: navigation never alters structure; SPACE only toggles
  visibility; no mode state emerges.

## Decomposition

- Confirm arrow navigation keeps cursor in text and preserves context (no
  jumps).
- Verify folding toggles visibility only and does not change selection or
  structure.
- Check any structure cues (if present) follow the cursor without extra
  selection.
- Dry-run tutorial reading section; note any friction or invariant gaps.

## Progress

- Added SPACE folding test to ensure visibility-only toggling preserves
  selection/structure.
- Added expand/collapse-all test to confirm bulk visibility changes preserve
  selection and tree identity.
- Refactored tests to use Pilot synchronization (press/pause(None)) instead of
  app internals or sleeps.
- Lobby-to-document flow now opens Logging Overview with a heading-derived tree;
  Pilot coverage asserts top-level sections under the document title.
- Added Pilot coverage that folding and expand/collapse on the document heading
  tree leave the detail text unchanged.
- Tutorial-aligned reading/folding behaviors are covered end-to-end via the
  walkthrough test; no open gaps remain.

## Status

Closed: reading/folding behavior matches the tutorial and invariants, with Pilot
coverage in place.

## Dependencies / Enables

- depends_on: Task 2.
- enables: Task 4 (palette edits), Task 5 (persistence), Task 6 (tutorial
  trace).
