# Task 3: Document Reading and Folding Experience

Category: viewer / interaction  
Depends on: Task 2  
Enables: Task 4, Task 5, Task 6

## Goal

Make reading and folding match the “Read Naturally” portion of the tutorial while honoring the folding and navigation invariants.

## In-Scope

- Arrow-key navigation with surrounding context retained.
- SPACE toggles visibility only; folding never changes structure or selection.
- Cursor always remains in text; active node inferred from cursor.

## Non-Goals

- Introducing node-selection modes, altering folding to affect structure, or adding new navigation metaphors.

## Acceptance

- “Read Naturally” in `docs/tutorials/tui_logging_walkthrough.md` executes cleanly.
- Invariants hold: navigation never alters structure; SPACE only toggles visibility; no mode state emerges.

## Decomposition

- Confirm arrow navigation keeps cursor in text and preserves context (no jumps).
- Verify folding toggles visibility only and does not change selection or structure.
- Check any structure cues (if present) follow the cursor without extra selection.
- Dry-run tutorial reading section; note any friction or invariant gaps.

## Dependencies / Enables

- depends_on: Task 2.  
- enables: Task 4 (palette edits), Task 5 (persistence), Task 6 (tutorial trace).
